import unittest
from PIL import Image,ImageDraw
from estado_salvar import estado_visual

class Estado(unittest.TestCase):
 def imagem(self,cor):
  im=Image.new('RGB',(60,20),(45,45,45))
  ImageDraw.Draw(im).text((3,4),'Salvar',fill=(cor,cor,cor))
  return im
 def test_ativo_e_cinza_desativado(self):
  ativo=self.imagem(245)
  self.assertIs(estado_visual(ativo,ativo),True)
  self.assertIs(estado_visual(ativo,self.imagem(125)),False)
 def test_janela_encoberta_nao_confirma(self):
  self.assertIsNone(estado_visual(self.imagem(245),Image.new('RGB',(60,20),'white')))
 def test_regiao_vazia_nao_confirma_desativacao(self):
  self.assertIsNone(estado_visual(self.imagem(245),Image.new('RGB',(60,20),(45,45,45))))
 def test_imagem_sem_referencia_clara_nao_confirma(self):
  self.assertIsNone(estado_visual(self.imagem(120),self.imagem(120)))
if __name__=='__main__':unittest.main()
