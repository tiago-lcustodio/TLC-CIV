"""Interface navegável da árvore tecnológica, gerada a partir do catálogo."""
import pygame
from data import TECNOLOGIAS
from requirements import MotorRequisitos
import research
from tech_layout import gerar_layout, limitar_scroll, centralizar_no, dependencias

CORES = {
    'Concluída': ((46,77,60), (104,175,121)),
    'Em pesquisa': ((39,67,96), (105,178,239)),
    'Disponível': ((76,68,47), (214,180,99)),
    'Bloqueada': ((48,52,60), (108,114,125)),
}


def abrir(jogo):
    jogo.tech_layout = gerar_layout(TECNOLOGIAS)
    jogo.tech_scroll = (0,0)
    jogo.tech_foco = jogo.jogador_humano.pesquisa_atual or next(
        iter(research.disponiveis(jogo.jogador_humano,jogo)),next(iter(TECNOLOGIAS),None))
    jogo.tech_centralizar = True
    jogo.tech_mensagem = ''
    jogo.tech_acoes = []
    jogo.tech_arrasto = False
    jogo.tech_view = None


def estado(jogo,nome):
    j = jogo.jogador_humano
    if nome in j.tecnologias:
        return 'Concluída'
    if nome == j.pesquisa_atual:
        return 'Em pesquisa'
    if research.verificar_pesquisa(j,nome,jogo)[0]:
        return 'Disponível'
    return 'Bloqueada'


def texto(jogo,valor,fonte,cor,x,y,largura):
    if largura <= 0:
        return
    valor = str(valor)
    if fonte.size(valor)[0] > largura:
        while valor and fonte.size(valor+'…')[0] > largura:
            valor = valor[:-1]
        valor += '…'
    jogo.tela.blit(fonte.render(valor,True,cor),(x,y))


def _efeitos(jogo,dados):
    desbloqueios = sorted(n for _,n in MotorRequisitos.desbloqueios_da_fonte(dados) if n)
    modificadores = [jogo._descricao_modificador(m) for m in dados.get('modificadores',[])] if hasattr(jogo,'_descricao_modificador') else [
        f'{m.get("atributo","").replace("_por_turno","")} {m.get("valor",0):+g}/t'
        for m in dados.get('modificadores',[])]
    return ', '.join(desbloqueios+modificadores) or 'Nenhum efeito direto'


def _no(jogo,nome,rect,taxa):
    j = jogo.jogador_humano
    dados = TECNOLOGIAS[nome]
    situacao = estado(jogo,nome)
    fundo,borda = CORES[situacao]
    pygame.draw.rect(jogo.tela,fundo,rect,border_radius=7)
    pygame.draw.rect(jogo.tela,borda,rect,2,border_radius=7)
    if nome == jogo.tech_foco:
        pygame.draw.rect(jogo.tela,(245,235,205),rect.inflate(6,6),2,border_radius=9)
    x,y = rect.x+9,rect.y+7
    tem_icone=jogo.assets.desenhar(jogo.tela,'tecnologia',nome,(x,y-1),20)
    if not tem_icone:
        pygame.draw.circle(jogo.tela,borda,(x+5,y+7),5)
    desloc=24 if tem_icone else 15
    texto(jogo,nome,jogo.fonte_negrito,(246,244,237),x+desloc,y,rect.width-18-desloc)
    texto(jogo,situacao,jogo.fonte_pequena,borda,x,y+22,rect.width-18)
    custo = research.custo_ciencia(nome,jogo)
    if situacao == 'Em pesquisa':
        progresso = j.progresso_pesquisa
        detalhe = f'{progresso}/{custo} ciência'
    elif situacao == 'Concluída':
        detalhe = f'{custo} ciência | concluída'
    else:
        eta = research.estimativa(j,nome,taxa,jogo) if situacao=='Disponível' else None
        detalhe = f'{custo} ciência' + (f' | ~{eta}t' if eta is not None else '')
    texto(jogo,detalhe,jogo.fonte_pequena,(222,226,230),x,y+40,rect.width-18)
    barra = pygame.Rect(x,rect.bottom-12,rect.width-18,5)
    pygame.draw.rect(jogo.tela,(25,29,35),barra,border_radius=2)
    fracao = 1 if situacao=='Concluída' else (min(1,j.progresso_pesquisa/max(1,custo)) if situacao=='Em pesquisa' else 0)
    if fracao > 0:
        pygame.draw.rect(jogo.tela,borda,(barra.x,barra.y,max(1,int(barra.width*fracao)),barra.height),border_radius=2)


def desenhar(jogo):
    j = jogo.jogador_humano
    taxa = jogo.taxas_civilizacao(j)['ciencia']
    tela = jogo.tela
    largura = max(1,min(1500,jogo.largura_tela-24))
    altura = max(1,min(950,jogo.altura_tela-24))
    caixa = pygame.Rect((jogo.largura_tela-largura)//2,(jogo.altura_tela-altura)//2,largura,altura)
    pygame.draw.rect(tela,(39,43,50),caixa,border_radius=10)
    pygame.draw.rect(tela,j.cor,caixa,2,border_radius=10)
    x = caixa.x+14
    util = max(1,largura-28)
    texto(jogo,'Árvore tecnológica',jogo.fonte_grande,(245,235,190),x,caixa.y+12,util-76)
    texto(jogo,f'Era {j.era} | Ciência: {j.ciencia} | {taxa:+g}/turno',jogo.fonte_negrito,(225,225,230),x,caixa.y+43,util)
    atual = j.pesquisa_atual
    atual_txt = f'{atual} — {j.progresso_pesquisa}/{research.custo_ciencia(atual,jogo)}' if atual else 'Nenhuma pesquisa ativa'
    texto(jogo,atual_txt,jogo.fonte_pequena,(170,202,237),x,caixa.y+64,util)
    fechar = pygame.Rect(caixa.right-76,caixa.y+12,62,27)
    jogo.botao(fechar,'Fechar')
    jogo.tech_acoes = [(fechar,'fechar',None)]

    # A interface permanece segura em janelas muito pequenas.
    if largura < 440 or altura < 350:
        jogo.tech_view = None
        texto(jogo,'Amplie a janela para navegar na árvore.',jogo.fonte,(235,200,150),x,caixa.y+100,util)
        return

    view = pygame.Rect(x,caixa.y+87,util,max(1,altura-259))
    jogo.tech_view = view
    layout = jogo.tech_layout
    if jogo.tech_centralizar and jogo.tech_foco in layout['nos']:
        jogo.tech_scroll = centralizar_no(jogo.tech_foco,view.width,view.height,layout)
        jogo.tech_centralizar = False
    sx,sy = limitar_scroll(*jogo.tech_scroll,view.width,view.height,layout)
    jogo.tech_scroll = (sx,sy)
    # Centraliza o grafo quando há espaço ocioso, sem afetar a rolagem.
    ox = view.x-sx+max(0,(view.width-layout['largura'])//2)
    oy = view.y-sy
    pygame.draw.rect(tela,(29,33,39),view,border_radius=4)
    clip = tela.get_clip()
    tela.set_clip(view.clip(clip))
    try:
        for era,ex,ew in layout['eras']:
            faixa = pygame.Rect(ox+ex,oy+6,ew,28)
            pygame.draw.rect(tela,(56,61,69),faixa,border_radius=4)
            texto(jogo,era,jogo.fonte_negrito,(222,218,196),faixa.x+9,faixa.y+5,faixa.width-18)
        foco = jogo.tech_foco
        # Desenha conexões antes dos cartões; realça as relacionadas ao foco.
        for origem,destino,pontos in sorted(layout['arestas'],key=lambda a: foco in a[:2]):
            ativa = foco in (origem,destino)
            cor = (216,191,126) if ativa else ((112,162,129) if origem in j.tecnologias else (83,90,102))
            p = [(ox+a,oy+b) for a,b in pontos]
            pygame.draw.lines(tela,cor,False,p,3 if ativa else 2)
            a,b = p[-1]
            pygame.draw.polygon(tela,cor,[(a,b),(a-7,b-4),(a-7,b+4)])
        for nome,(nx,ny,nw,nh) in layout['nos'].items():
            rect = pygame.Rect(ox+nx,oy+ny,nw,nh)
            if not view.colliderect(rect):
                continue
            _no(jogo,nome,rect,taxa)
            jogo.tech_acoes.append((rect.clip(view),'foco',nome))
    finally:
        tela.set_clip(clip)
    pygame.draw.rect(tela,(75,82,93),view,1,border_radius=4)

    # Indicadores de posição na árvore.
    def trilho(rect,visivel,total,pos):
        pygame.draw.rect(tela,(50,56,64),rect,border_radius=2)
        if total>visivel:
            tamanho=max(8,int(rect.width*visivel/total))
            desloc=int((rect.width-tamanho)*pos/max(1,total-visivel))
            pygame.draw.rect(tela,(130,148,168),(rect.x+desloc,rect.y,tamanho,rect.height),border_radius=2)
        else:
            pygame.draw.rect(tela,(78,89,103),rect,border_radius=2)
    trilho(pygame.Rect(x,view.bottom+4,util,4),view.width,layout['largura'],sx)

    y = view.bottom+14
    foco = jogo.tech_foco
    dados = TECNOLOGIAS.get(foco,{})
    if dados:
        situacao = estado(jogo,foco)
        ok,motivo = research.verificar_pesquisa(j,foco,jogo)
        texto(jogo,f'{foco}  |  {situacao}  |  {research.custo_ciencia(foco,jogo)} ciência',
              jogo.fonte_negrito,CORES[situacao][1],x,y,util)
        prereqs = dependencias(dados)
        texto(jogo,'Pré-requisitos: '+(', '.join(prereqs) or 'nenhum'),jogo.fonte_pequena,(220,222,225),x,y+23,util)
        texto(jogo,'Efeitos: '+_efeitos(jogo,dados),jogo.fonte_pequena,(220,222,225),x,y+42,util)
        eta=research.estimativa(j,foco,taxa) if ok else None
        detalhe=('Estimativa: '+str(eta)+' turno(s)' if eta is not None else 'Sem ciência por turno') if ok else motivo
        texto(jogo,jogo.tech_mensagem or detalhe,jogo.fonte_pequena,(240,211,151),x,y+61,util)
    else:
        ok=False
        texto(jogo,'Nenhuma tecnologia cadastrada.',jogo.fonte,(220,220,220),x,y,util)

    by = caixa.bottom-63
    gap=6
    bw=(util-3*gap)//4
    for i,(label,acao,valor,ativo) in enumerate([
        ('< Anterior','mover',(-240,0),sx>0),
        ('Próximo >','mover',(240,0),sx+view.width<layout['largura']),
        ('Pausar','pesquisar',None,atual is not None),
        ('Pesquisar','pesquisar',foco,ok and foco!=atual),
    ]):
        rect=pygame.Rect(x+i*(bw+gap),by,bw,29)
        jogo.botao(rect,label,ativo)
        if ativo:
            jogo.tech_acoes.append((rect,acao,valor))
    texto(jogo,'Clique em uma tecnologia para inspecionar | Setas / roda / arraste com botão direito para navegar',
          jogo.fonte_pequena,(165,177,191),x,caixa.bottom-23,util)


def _mover(jogo,dx,dy):
    view = jogo.tech_view
    if view is None:
        return
    x,y = jogo.tech_scroll
    jogo.tech_scroll = limitar_scroll(x+dx,y+dy,view.width,view.height,jogo.tech_layout)


def tratar_evento(jogo,evento):
    if evento.type == pygame.KEYDOWN:
        if evento.key == pygame.K_ESCAPE:
            jogo.modal=None
            jogo.tech_arrasto=False
            return
        direcoes={pygame.K_LEFT:(-120,0),pygame.K_RIGHT:(120,0),
                  pygame.K_UP:(0,-90),pygame.K_DOWN:(0,90)}
        if evento.key in direcoes:
            _mover(jogo,*direcoes[evento.key])
        elif evento.key == pygame.K_HOME:
            jogo.tech_scroll=(0,0)
        elif evento.key == pygame.K_END:
            jogo.tech_scroll=(jogo.tech_layout['largura'],0)
        return
    if evento.type == pygame.MOUSEWHEEL:
        if pygame.key.get_mods() & pygame.KMOD_SHIFT:
            _mover(jogo,-evento.y*120,0)
        else:
            view=jogo.tech_view
            if view is not None and jogo.tech_layout['altura']<=view.height:
                _mover(jogo,-evento.y*120,0)
            else:
                _mover(jogo,0,-evento.y*90)
        if getattr(evento,'x',0):
            _mover(jogo,-evento.x*120,0)
        return
    if evento.type == pygame.MOUSEBUTTONUP and evento.button in (2,3):
        jogo.tech_arrasto=False
        return
    if evento.type == pygame.MOUSEMOTION and jogo.tech_arrasto:
        _mover(jogo,-evento.rel[0],-evento.rel[1])
        return
    if evento.type != pygame.MOUSEBUTTONDOWN:
        return
    if evento.button in (2,3):
        jogo.tech_arrasto=bool(jogo.tech_view and jogo.tech_view.collidepoint(evento.pos))
        return
    if evento.button != 1:
        return
    for rect,acao,valor in jogo.tech_acoes:
        if not rect.collidepoint(evento.pos):
            continue
        if acao=='fechar':
            jogo.modal=None
        elif acao=='mover':
            _mover(jogo,*valor)
        elif acao=='foco':
            jogo.tech_foco=valor
            jogo.tech_mensagem=''
        elif acao=='pesquisar':
            ok,motivo=research.selecionar(jogo.jogador_humano,valor,jogo)
            jogo.tech_mensagem=(('Pesquisa selecionada: '+valor) if valor else 'Pesquisa pausada; ciência devolvida.') if ok else motivo
        break
