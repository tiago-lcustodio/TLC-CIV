"""Central de ajuda: tutorial acompanhado, atalhos, enciclopédia e preferências."""
import pygame
import handbook as hb
import panel_ui as theme
import preferences as prefs
import audio
from ui_text import quebrar_texto

ABAS=('Guia','Enciclopédia','Atalhos','Preferências')


class CentralAjuda:
    def __init__(self,aba='Guia'):
        self.aba=aba; self.pagina=0; self.cat=0; self.consulta=''; self.foco=None
        self.detalhe_scroll=0; self.acoes=[]; self.fechada=False;self.msg=""
        self.font=pygame.font.SysFont('arial',16)
        self.small=pygame.font.SysFont('arial',14)
        self.bold=pygame.font.SysFont('arial',17,bold=True)
        self.title=pygame.font.SysFont('georgia',27,bold=True)

    def texto(self,tela,texto,x,y,w,fonte=None,cor=theme.TEXTO):
        fonte=fonte or self.small; valor=str(texto)
        if w<5:return
        if fonte.size(valor)[0]>w:
            while valor and fonte.size(valor+'…')[0]>w:valor=valor[:-1]
            valor+='…'
        tela.blit(fonte.render(valor,True,cor),(x,y))

    def texto_linhas(self,tela,texto,x,y,w,limite,fonte=None,cor=theme.TEXTO):
        fonte=fonte or self.font
        for linha in quebrar_texto(str(texto),fonte,w):
            if y+fonte.get_linesize()>limite:break
            tela.blit(fonte.render(linha,True,cor),(x,y));y+=fonte.get_linesize()+3
        return y

    def botao(self,tela,r,label,acao,valor=None,ativo=True,destaque=False):
        cor=(92,154,161) if destaque else (55,69,81) if ativo else (36,44,51)
        if ativo and r.collidepoint(pygame.mouse.get_pos()):cor=tuple(min(255,c+16) for c in cor)
        pygame.draw.rect(tela,cor,r,border_radius=6);pygame.draw.rect(tela,theme.BORDA,r,1,border_radius=6)
        s=self.small.render(str(label),True,(18,34,43) if destaque else theme.TEXTO if ativo else theme.SUAVE)
        if s.get_width()>r.width-8:self.texto(tela,label,r.x+4,r.y+5,r.width-8)
        else:tela.blit(s,s.get_rect(center=r.center))
        if ativo:self.acoes.append((r,acao,valor))

    def desenhar(self,tela,jogo=None):
        w,h=tela.get_size();cw=min(1050,w-24);ch=min(680,h-24)
        caixa=pygame.Rect((w-cw)//2,(h-ch)//2,cw,ch);self.acoes=[]
        sombra=pygame.Surface((w,h),pygame.SRCALPHA);sombra.fill((4,10,17,155));tela.blit(sombra,(0,0))
        pygame.draw.rect(tela,theme.FUNDO,caixa,border_radius=12);pygame.draw.rect(tela,theme.BORDA,caixa,2,border_radius=12)
        x=caixa.x+16; util=cw-32; direita=caixa.right-16
        self.texto(tela,'Central de ajuda',x,caixa.y+10,util-50,self.title,theme.OURO)
        self.botao(tela,pygame.Rect(direita-32,caixa.y+11,32,30),'X','fechar')
        if cw<530 or ch<420:
            self.texto_linhas(tela,'Amplie a janela para consultar a central. Esc fecha a tela.',x,caixa.y+65,util,caixa.bottom-20)
            return
        y=caixa.y+52;aw=(util-15)//4
        for i,a in enumerate(ABAS):
            self.botao(tela,pygame.Rect(x+i*(aw+5),y,aw,32),a,'aba',a,destaque=self.aba==a)
        y+=47;rodape=caixa.bottom-45
        if self.aba=='Guia':
            status=hb.progresso(jogo)
            self.pagina=max(0,min(len(hb.GUIA)-1,self.pagina))
            titulo,corpo,dica=hb.GUIA[self.pagina]
            self.texto(tela,f'Etapa {self.pagina+1}/{len(hb.GUIA)}  ·  {sum(status)}/{len(status)} marcos alcançados',x,y,util,self.bold,theme.OURO)
            y+=29
            for i in range(len(status)):
                rw=(util-6*(len(status)-1))//len(status)
                r=pygame.Rect(x+i*(rw+6),y,rw,8)
                pygame.draw.rect(tela,theme.POSITIVO if status[i] else (96,157,171) if i==self.pagina else theme.BORDA,r,border_radius=3)
                self.acoes.append((r.inflate(0,12),'ir',i))
            y+=25
            self.texto(tela,titulo,x,y,util,self.title,theme.TEXTO);y+=39
            y=self.texto_linhas(tela,corpo,x,y,util,rodape-80)+8
            if y<rodape-25:self.texto_linhas(tela,dica,x,y,util,rodape-12,cor=theme.SUAVE)
            self.botao(tela,pygame.Rect(x,rodape,110,30),'Anterior','pag',-1,self.pagina>0)
            self.botao(tela,pygame.Rect(direita-110,rodape,110,30),'Próxima','pag',1,self.pagina<len(hb.GUIA)-1)
        elif self.aba=='Enciclopédia':
            cat,ident=hb.CATEGORIAS[self.cat]
            self.botao(tela,pygame.Rect(x,y,28,28),'‹','cat',-1)
            self.botao(tela,pygame.Rect(x+32,y,145,28),cat,'cat',1,True,True)
            self.botao(tela,pygame.Rect(x+181,y,28,28),'›','cat',1)
            campo=pygame.Rect(x+218,y,max(70,util-258),28)
            pygame.draw.rect(tela,(18,25,32),campo,border_radius=5);pygame.draw.rect(tela,theme.BORDA,campo,1,border_radius=5)
            self.texto(tela,self.consulta+'|' if self.consulta else 'Digite para buscar…',campo.x+7,campo.y+6,campo.width-14,cor=theme.TEXTO if self.consulta else theme.SUAVE)
            self.botao(tela,pygame.Rect(direita-32,y,32,28),'×','limpar')
            y+=39
            lista=hb.buscar(ident,self.consulta); split=util>=730
            if self.foco and self.foco not in lista:self.foco=None
            if self.foco and not split: self._detalhe(tela,self.foco,x,y,util,rodape-4);self.botao(tela,pygame.Rect(x,rodape,130,30),'Voltar à lista','voltar')
            else:
                lw=util//2-12 if split else util
                n=max(1,(rodape-y-24)//30);ultima=max(0,(len(lista)-1)//n);self.pagina=max(0,min(ultima,self.pagina))
                self.texto(tela,f'{len(lista)} registros',x,y,lw,cor=theme.SUAVE);y+=23
                for i,item in enumerate(lista[self.pagina*n:(self.pagina+1)*n]):
                    r=pygame.Rect(x,y+i*30,lw,27)
                    self.botao(tela,r,item[1],'ficha',item,destaque=item==self.foco)
                if split:
                    dx=x+lw+18;pygame.draw.line(tela,theme.BORDA,(dx-8,y-23),(dx-8,rodape-8))
                    if self.foco:self._detalhe(tela,self.foco,dx,y-23,util-lw-18,rodape-4)
                    else:self.texto_linhas(tela,'Escolha um item para consultar atributos, requisitos e desbloqueios.',dx,y,util-lw-18,rodape-5,cor=theme.SUAVE)
                self.botao(tela,pygame.Rect(x,rodape,40,28),'‹','pag',-1,self.pagina>0)
                self.botao(tela,pygame.Rect(x+lw-40,rodape,40,28),'›','pag',1,self.pagina<ultima)
                self.texto(tela,f'{self.pagina+1}/{ultima+1}',x+48,rodape+7,lw-96)
        elif self.aba=='Atalhos':
            n=max(1,(rodape-y)//29); ultima=max(0,(len(hb.ATALHOS)-1)//n);self.pagina=min(ultima,max(0,self.pagina))
            for i,(tecla,acao) in enumerate(hb.ATALHOS[self.pagina*n:(self.pagina+1)*n]):
                yy=y+i*29; self.texto(tela,tecla,x,yy,min(165,util//3),self.bold,theme.OURO)
                self.texto(tela,acao,x+min(174,util//3+8),yy,util-min(174,util//3+8))
            self.botao(tela,pygame.Rect(x,rodape,50,28),'‹','pag',-1,self.pagina>0)
            self.botao(tela,pygame.Rect(direita-50,rodape,50,28),'›','pag',1,self.pagina<ultima)
        else:self._preferencias(tela,x,y,util,rodape)
        if self.aba=='Guia' and jogo is None:self.texto(tela,'Os marcos são acompanhados durante a partida.',x+120,rodape+7,util-250,cor=theme.SUAVE)

    def _detalhe(self,tela,item,x,y,w,limite):
        tipo,nome=item; self.texto(tela,nome,x,y,w,self.title,theme.OURO);y+=37
        linhas=[]
        for rotulo,valor in hb.ficha(tipo,nome):
            linhas.append((rotulo,self.bold,theme.SUAVE))
            linhas.extend((l,self.small,theme.TEXTO) for l in quebrar_texto(valor,self.small,w))
            linhas.append(('',self.small,theme.TEXTO))
        cap=max(1,(limite-y-25)//23);self.detalhe_scroll=max(0,min(self.detalhe_scroll,max(0,len(linhas)-cap)))
        for linha,fonte,cor in linhas[self.detalhe_scroll:self.detalhe_scroll+cap]:
            self.texto(tela,linha,x,y,w,fonte,cor);y+=23
        if len(linhas)>cap:self.texto(tela,'Roda do mouse / ↑ ↓ para mais detalhes',x,limite-20,w,cor=theme.SUAVE)

    def _preferencias(self,tela,x,y,w,rodape):
        for k,rotulo in [('som','Som geral'),('musica','Volume da música'),('efeitos','Volume dos efeitos'),
                         ('movimento_reduzido','Reduzir flashes e animações'),('alto_contraste','Fronteiras de alto contraste'),
                         ('tutorial_inicial','Mostrar guia na nova partida')]:
            if y+34>rodape:break
            v=prefs.DADOS[k]
            self.texto(tela,rotulo,x,y+6,w-145,self.font)
            if type(v) is bool:
                self.botao(tela,pygame.Rect(x+w-115,y,115,32),'Ligado' if v else 'Desligado','pref',k,destaque=v)
            else:
                self.botao(tela,pygame.Rect(x+w-138,y,30,30),'−','vol',(k,-.05))
                self.texto(tela,f'{round(v*100)}%',x+w-101,y+7,60,self.bold,theme.OURO)
                self.botao(tela,pygame.Rect(x+w-32,y,32,30),'+','vol',(k,.05))
            y+=39
        if y+18<=rodape:self.texto(tela,self.msg or 'Preferências aplicadas imediatamente e salvas neste computador.',x,y+2,w,cor=theme.SUAVE)

    def evento(self,e):
        if e.type==pygame.KEYDOWN:
            if e.key==pygame.K_ESCAPE:
                if self.aba=='Enciclopédia' and self.foco:self.foco=None;return
                self.fechada=True;return
            if e.key in (pygame.K_F1,pygame.K_F2,pygame.K_F3):
                self.aba={pygame.K_F1:'Guia',pygame.K_F2:'Enciclopédia',pygame.K_F3:'Preferências'}[e.key];self.pagina=0;self.foco=None;return
            if self.aba=='Enciclopédia':
                if e.key in (pygame.K_UP,pygame.K_DOWN) and self.foco:self.detalhe_scroll+=1 if e.key==pygame.K_DOWN else -1;return
                if e.key==pygame.K_BACKSPACE:self.consulta=self.consulta[:-1]
                elif getattr(e,'unicode','').isprintable() and e.unicode and len(self.consulta)<60:self.consulta+=e.unicode
                else:return
                self.foco=None;self.pagina=0
            elif e.key in (pygame.K_LEFT,pygame.K_RIGHT):self.pagina+=1 if e.key==pygame.K_RIGHT else -1
        elif e.type==pygame.MOUSEWHEEL:
            if self.aba=='Enciclopédia' and self.foco:self.detalhe_scroll-=e.y*2
            else:self.pagina-=e.y
        elif e.type==pygame.MOUSEBUTTONDOWN and e.button==1:
            for r,acao,v in self.acoes:
                if not r.collidepoint(e.pos):continue
                if acao=='fechar':self.fechada=True
                elif acao=='aba':self.aba=v;self.pagina=0;self.foco=None
                elif acao=='pag':self.pagina+=v
                elif acao=='ir':self.pagina=v
                elif acao=='cat':self.cat=(self.cat+v)%len(hb.CATEGORIAS);self.pagina=0;self.foco=None
                elif acao=='limpar':self.consulta='';self.pagina=0;self.foco=None
                elif acao=='ficha':self.foco=v;self.detalhe_scroll=0
                elif acao=='voltar':self.foco=None
                elif acao=='pref':
                    salvo=prefs.definir(v,not prefs.DADOS[v]);audio.SISTEMA.aplicar_preferencias()
                    self.msg='' if salvo else 'Alterado nesta sessão, mas não foi possível salvar no computador.'
                elif acao=='vol':
                    k,delta=v;salvo=prefs.definir(k,max(0,min(1,round(prefs.DADOS[k]+delta,2))));audio.SISTEMA.aplicar_preferencias()
                    self.msg='' if salvo else 'Alterado nesta sessão, mas não foi possível salvar no computador.'
                break


def abrir(jogo,aba='Guia'):
    jogo.central_ajuda=CentralAjuda(aba);jogo.modal='central_ajuda';jogo.menu_aberto=None


def tratar(jogo,e):
    jogo.central_ajuda.evento(e)
    if jogo.central_ajuda.fechada:jogo.modal=None
