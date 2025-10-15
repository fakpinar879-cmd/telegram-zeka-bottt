import win32serviceutil
import win32service
import win32event
import servicemanager
import socket
import sys
import os
import subprocess

class TelegramBotService(win32serviceutil.ServiceFramework):
    _svc_name_ = "TelegramZekaBot"
    _svc_display_name_ = "Telegram Zeka Bot Service"
    _svc_description_ = "Telegram Zeka Bot Windows Servisi"

    def __init__(self, args):
        win32serviceutil.ServiceFramework.__init__(self, args)
        self.hWaitStop = win32event.CreateEvent(None, 0, 0, None)
        socket.setdefaulttimeout(60)
        self.process = None

    def SvcStop(self):
        self.ReportServiceStatus(win32service.SERVICE_STOP_PENDING)
        if self.process:
            self.process.terminate()
        win32event.SetEvent(self.hWaitStop)

    def SvcDoRun(self):
        servicemanager.LogMsg(servicemanager.EVENTLOG_INFORMATION_TYPE,
                             servicemanager.PYS_SERVICE_STARTED,
                             (self._svc_name_, ''))
        self.main()

    def main(self):
        # Bot dosyasının bulunduğu dizin
        bot_dir = r"C:\Users\muratnet\Desktop\yapayzekaPYtn.py"
        bot_file = os.path.join(bot_dir, "telegram_zeka_bot.py")
        
        os.chdir(bot_dir)
        
        while True:
            try:
                # Bot'u başlat
                self.process = subprocess.Popen([sys.executable, bot_file])
                
                # Servis durdurulana kadar bekle
                result = win32event.WaitForSingleObject(self.hWaitStop, win32event.INFINITE)
                if result == win32event.WAIT_OBJECT_0:
                    break
                    
            except Exception as e:
                servicemanager.LogErrorMsg(f"Bot hatası: {str(e)}")
                # 30 saniye bekle ve tekrar dene
                win32event.WaitForSingleObject(self.hWaitStop, 30000)

if __name__ == '__main__':
    if len(sys.argv) == 1:
        servicemanager.Initialize()
        servicemanager.PrepareToHostSingle(TelegramBotService)
        servicemanager.StartServiceCtrlDispatcher()
    else:
        win32serviceutil.HandleCommandLine(TelegramBotService)