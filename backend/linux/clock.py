"""Explicit, single-use clock correction on a stopped BT06; never restart it."""
import secrets
import subprocess
import threading
import time
import json
from copy import deepcopy
from datetime import datetime,timezone

from backend.common.bt06_gatt import ProtocolError,ReadCommand,read_request
from backend.common.clock_control import clock_basis,clock_frame,verify_clock
from backend.common.recording_store import decode_inventory
from .configuration import ChangeJournal,binding,complete,same_configuration
from .history_inventory import inventory
from .settings_reader import retrieve_settings


def host_time_ready():
    try:result=subprocess.run(['timedatectl','show','-p','NTPSynchronized','--value'],capture_output=True,text=True,timeout=3,check=True)
    except (OSError,subprocess.SubprocessError) as error:raise ProtocolError('Synchronisierung der Hostuhr nicht prüfbar; keine Uhränderung.') from error
    if result.stdout.strip()!='yes':raise ProtocolError('Hostuhr ist nicht als synchronisiert bestätigt; keine Uhränderung.')


class ClockWorkflow:
    def __init__(self,receiver,jobs,settings,history,configuration):
        self.receiver,self.jobs,self.settings,self.history,self.configuration=receiver,jobs,settings,history,configuration
        self.root=settings.root/'clock-changes';self.lock=threading.RLock();self.pending=None

    def status(self):
        with self.lock:
            item=self.pending
            if item and (time.monotonic()>=item['deadline'] or binding(self.receiver.status()['config'])!=item['binding']):self.pending=item=None
            if item:
                latest=self.settings.latest(item['device_id'])
                if not latest or latest['capture']!=item['capture']:self.pending=item=None
            public=deepcopy(item['public']) if item else None
            path=self.root/'latest.json';last=json.loads(path.read_text()) if path.exists() else None
            if last and last['status'] in ('checking','writing') and not self.jobs.busy():last['interrupted']=True
            return {'prepared':public,'last_change':last,'automatic_retry':False}

    def cancel(self,value):
        if value!={}:raise ValueError('Uhrvorbereitung verwerfen benötigt ein leeres Objekt.')
        with self.lock:self.pending=None
        return self.status()

    @staticmethod
    def stopped(observation):
        values=complete(observation)
        if values.get('recording_code') not in (1,2,4,5):raise ProtocolError('Uhränderung benötigt einen eindeutig gestoppten Logger.')
        return values

    def evidence(self,config):
        if not config.get('device') or config['device'].get('firmware')!='2.05':raise ProtocolError('Uhrpfad nur für verifiziertes BT06-2.05-Format.')
        logger='bt06-'+config['device']['id']
        for meta in self.history.snapshots():
            if meta['logger']!=logger or not meta.get('full_read_verified') or meta.get('transfer_scope')!='full':continue
            # A corrupt most recent full archive blocks the write, rather than
            # silently authorizing it through an older fallback.
            return clock_basis(self.history,logger,meta['id'])
        raise ProtocolError('Unabhängiger Jahresnachweis aus gesicherter Historie fehlt.')

    async def protect(self,config,client,progress,observation,journal=None):
        self.stopped(observation);failures=[]
        def failed(rows,error):failures.extend(rows)
        try:current=await inventory(client,progress,on_failure=failed)
        except ProtocolError:
            expected=[read_request(ReadCommand.LOG_STATUS).hex(),
                      (b'\x26\x4c\x01\x01'+observation['payloads']['log_status']+b'#').hex(),
                      read_request(ReadCommand.SELECT_ALL_HISTORY).hex(),'266c000323']
            if len(failures)!=4 or [r['DatenHex'] for r in failures]!=expected or [r['Richtung'] for r in failures]!=['TX','RX','TX','RX']:raise
            if journal:
                for row in failures:journal.note('inventory-unavailable',row['Richtung'],bytes.fromhex(row['DatenHex']))
            return {'count':None,'unread_history_loss_accepted':True,'scope_status':3}
        if current['status']!=observation['payloads']['log_status']:raise ProtocolError('Loggerzustand während Umfangsprüfung geändert.')
        if journal:
            for row in current['capture']:journal.note('inventory',row['Richtung'],bytes.fromhex(row['DatenHex']))
        decoded=decode_inventory(current['metadata']);count=decoded['count']
        if count:
            saved=await self.configuration.full_history(config,client,progress,observation['payloads'])
            if saved['count']!=count:raise ProtocolError('Vollauslesung widerspricht Umfang.')
            rows=self.history.rows(saved['logger'],saved['id'])
            if (len(rows)!=count or int(rows[0]['GeraeteSekunden'])!=decoded['first_device_seconds']
                    or int(rows[-1]['GeraeteSekunden'])!=decoded['last_device_seconds']):raise ProtocolError('Vollauslesung widerspricht Zeitgrenzen.')
            end=await inventory(client,progress)
            if end['metadata']!=current['metadata'] or end['status']!=current['status']:raise ProtocolError('Gerätebestand während Uhrvorbereitung geändert.')
            if journal:journal.history(saved)
        return {'count':count,'unread_history_loss_accepted':False}

    def prepare(self,value):
        if not isinstance(value,dict) or set(value)!={'accept_unread_history_loss'} or value['accept_unread_history_loss'] is not True:
            raise ValueError('Uhrvorbereitung benötigt ausdrückliche Zustimmung zu eventuell nicht lesbaren Gerätedaten.')
        config=self.receiver.status()['config'];proof=self.evidence(config);host_time_ready();selected=binding(config)
        async def operation(actual,progress):
            if binding(actual)!=selected:raise ProtocolError('Geräteauswahl geändert.')
            with self.lock:self.pending=None
            async with self.configuration.session(actual,progress) as client:
                before=await retrieve_settings(actual,progress,client=client);values=self.stopped(before)
                saved=self.settings.save(actual['device']['id'],before)
                protected=await self.protect(actual,client,progress,before)
            public={'kind':'clock-prepared','token':secrets.token_urlsafe(32),'year_basis':proof,
                    'timezone':'Europe/Berlin','clock_before':values,'history':protected,
                    'will_restart':False,'notice':'Einmaliger Uhr-Schreibversuch mit frischer Hostzeit. Keine Save-/Start-/Stop-Befehle; Rohantwort danach prüfen. Setter noch nicht am Gerät verifiziert.'}
            with self.lock:self.pending={'binding':selected,'device_id':actual['device']['id'],'capture':saved['capture'],
                                        'deadline':time.monotonic()+600,'public':public,'payloads':before['payloads']}
            return deepcopy(public)
        return self.jobs.start_task('clock_prepare',operation)

    def apply(self,value):
        if (not isinstance(value,dict) or set(value)!={'token','confirm_clock_change','confirm_history_loss'}
                or value['confirm_clock_change'] is not True or value['confirm_history_loss'] is not True):
            raise ValueError('Konkrete Uhrkorrektur und möglicher Gerätedatenverlust müssen bestätigt sein.')
        with self.lock:
            self.status();item=self.pending
            if not item or not isinstance(value['token'],str) or not secrets.compare_digest(value['token'],item['public']['token']):raise ValueError('Uhrvorbereitung fehlt, abgelaufen oder verbraucht.')
            self.pending=None;item=deepcopy(item)
        async def operation(config,progress):
            if binding(config)!=item['binding']:raise ProtocolError('Geräteauswahl geändert.')
            proof=self.evidence(config)
            if proof!=item['public']['year_basis']:raise ProtocolError('Jahresnachweis geändert; neu vorbereiten.')
            context={'preview':{'device_id':item['device_id'],'changes':[{'field':'device_clock','after':'current Europe/Berlin host time'}]}}
            journal=ChangeJournal(self.root,context)
            try:
                async with self.configuration.session(config,progress) as client:
                    before=await retrieve_settings(config,progress,client=client);self.stopped(before)
                    same_configuration(item['payloads'],before['payloads'])
                    protected=await self.protect(config,client,progress,before,journal)
                    host_time_ready();instant=datetime.now(timezone.utc);start=time.monotonic()
                    frame,target=clock_frame(instant,proof['year_base'])
                    journal.save(year_basis=proof,history_protection=protected,target_utc=instant.isoformat(),target_local=target.isoformat())
                    progress('writing_clock');await self.configuration.send(client,frame,'clock',journal)
                    # Clock first in retrieve_settings; the complete eight-query
                    # round must also finish within this bounded verification.
                    progress('verifying_clock');after=await retrieve_settings(config,progress,client=client)
                    elapsed=time.monotonic()-start
                    if abs((datetime.now(timezone.utc)-instant).total_seconds()-elapsed)>1:raise ProtocolError('Hostuhr während des Vorgangs gesprungen; keine Wiederholung.')
                    self.stopped(after);same_configuration(before['payloads'],after['payloads'])
                    calendar=verify_clock(after['payloads']['device_clock'],proof['year_base'],target,elapsed)
                    saved=self.settings.save(config['device']['id'],after)
                    journal.save(status='verified',settings_capture=saved['capture'],verified_calendar=calendar,
                                 recording_state_verified=True,notice='Uhr-Rohfelder rückgelesen. Neue Historienzeitkorrelation separat prüfen; Aufzeichnung bleibt gestoppt.')
                    return {'kind':'clock-verified','report':deepcopy(journal.report),'settings':saved}
            except BaseException:
                journal.save(status='uncertain' if journal.report['may_have_changed'] else 'blocked',notice='Kein bestätigter Gesamterfolg; Uhr nicht automatisch wiederholen oder zurückstellen.')
                raise
            finally:journal.close()
        return self.jobs.start_task('clock_write',operation)
