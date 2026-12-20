import sys, unittest
from types import SimpleNamespace as NS
from unittest.mock import Mock, patch
import recuperacao_saj as n

class Seletor(unittest.TestCase):
    def preparar(self,modo='filho'):
        self.clock=0;self.visiveis={1,2,3};self.ativo=1;self.enviado=[]
        self.pid={1:42,2:42,3:42,9:99}
        self.titulos={1:'Sistema de Automação da Justiça',2:'Digitalização de Peças Processuais',3:'Escolha o Tipo de Documento a ser Digitalizado',9:'Outro programa'}
        self.top=modo=='modal';self.nao_fecha=False;self.bloqueado=False
        def post(h,*args):
            self.enviado.append(h)
            if not self.nao_fecha:self.visiveis.discard(h)
        def enum_child(h,fn,e):
            for x in (2,3) if not self.top else (2,):fn(x,e)
        self.w=NS(IsWindow=lambda h:h in self.pid,IsWindowVisible=lambda h:h in self.visiveis,
            IsWindowEnabled=lambda h:not (self.bloqueado and h==3),GetForegroundWindow=lambda:self.ativo,
            GetWindowText=lambda h:self.titulos.get(h,''),GetAncestor=lambda h,f:1 if h in (1,2) or h==3 and not self.top else h,
            IsChild=lambda h,x:h==1 and (x==2 or x==3 and not self.top),GetWindow=lambda h,f:1 if h==3 and self.top else 0,
            GetParent=lambda h:1 if h==2 or h==3 and not self.top else 0,EnumChildWindows=enum_child,
            EnumWindows=lambda fn,e:[fn(h,e) for h in (1,3,9)],PostMessage=post)
        self.motor=NS(autos_hwnd=2,observador=NS(pid_saj=42),supervisor=NS(leitor=NS(pid=42),registrar=Mock()),log=Mock(),verificar=Mock(),aguardar=self.avancar)
        self.mods={'win32gui':self.w,'win32process':NS(GetWindowThreadProcessId=lambda h:(1,self.pid.get(h,99)))}
    def avancar(self,s):self.clock+=s
    def executar(self):
        with patch.dict(sys.modules,self.mods),patch.object(n.time,'monotonic',lambda:self.clock):
            return n.fechar_escolha_documento(self.motor)
    def test_filho_mdi_nao_detectado_como_modal(self):
        self.preparar();self.assertTrue(self.executar());self.assertEqual(self.enviado,[3])
    def test_modal_proprio(self):
        self.preparar('modal');self.ativo=3;self.assertTrue(self.executar());self.assertEqual(self.enviado,[3])
    def test_janela_estranha_nao_fecha(self):
        self.preparar();self.ativo=9
        with self.assertRaises(RuntimeError):self.executar()
        self.assertEqual(self.enviado,[])
    def test_titulo_igual_outro_pid(self):
        self.preparar();self.pid[3]=99;self.assertFalse(self.executar());self.assertEqual(self.enviado,[])
    def test_ausente(self):
        self.preparar();self.visiveis.discard(3);self.assertFalse(self.executar());self.assertEqual(self.enviado,[])
    def test_nao_fecha_pagina_principal(self):
        self.preparar();self.titulos[3]='Digitalização de Peças Processuais';self.assertFalse(self.executar());self.assertEqual(self.enviado,[])
    def test_bloqueado(self):
        self.preparar();self.bloqueado=True
        with self.assertRaises(RuntimeError):self.executar()
        self.assertEqual(self.enviado,[])
    def test_fechamento_sem_confirmacao_interrompe(self):
        self.preparar();self.nao_fecha=True
        with self.assertRaises(RuntimeError):self.executar()
        self.assertEqual(self.enviado,[3]);self.assertLess(self.clock,3.2)
    def test_parada_manual(self):
        self.preparar();self.motor.verificar.side_effect=RuntimeError('parada manual')
        with self.assertRaisesRegex(RuntimeError,'parada manual'):self.executar()
        self.assertEqual(self.enviado,[])

if __name__=='__main__':unittest.main()
