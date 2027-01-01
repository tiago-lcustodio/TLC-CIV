"""Motor de combate v0.30, independente da interface gráfica."""
from data import UNIDADES
from events import ON_COMBAT_END
from modifiers import MotorModificadores
import diplomacy

def _som(nome):
    try:
        import audio
        audio.efeito(nome)
    except (ImportError,ModuleNotFoundError):
        pass

CURA_REPOUSO = 15


def hostis(jogo, a, b):
    if a == b:
        return False
    ja, jb = jogo.jogador_por_id(a), jogo.jogador_por_id(b)
    return bool(ja and jb and (((ja.tipo == 'barbaro') != (jb.tipo == 'barbaro')) or diplomacy.em_guerra(ja,jb)))


def distancia(a,b,mundo=None):
    return mundo.distancia(a,b) if hasattr(mundo,'distancia') else max(abs(a.x-b.x),abs(a.y-b.y))


def pode_atacar(u):
    return u.forca > 0 and u.alcance > 0 and u.vida > 0 and not u.esta_embarcada


def a_distancia(u):
    return u.alcance > 1


def verificar(jogo, a, b):
    if a not in jogo.unidades or b not in jogo.unidades or a is b:
        return False, 'Unidade inexistente.'
    if not hostis(jogo, a.dono_id, b.dono_id):
        return False, 'Não há guerra entre essas civilizações.'
    if not pode_atacar(a):
        return False, 'Essa unidade não pode atacar.'
    if a.movimento <= 0:
        return False, 'Movimento esgotado.'
    if b.vida <= 0 or b.esta_embarcada:
        return False, 'Alvo indisponível.'
    jogador = jogo.jogador_por_id(a.dono_id)
    if (b.x,b.y) not in jogador.visivel:
        return False, 'Alvo fora da visão.'
    if distancia(a,b,getattr(jogo,'mundo',None)) > a.alcance:
        return False, 'Alvo fora do alcance.'
    if not a_distancia(a) and a.dominio != b.dominio:
        return False, 'Combate corpo a corpo exige o mesmo domínio.'
    return True, ''


def atributo(jogo, u, nome):
    jogador = jogo.jogador_por_id(u.dono_id)
    mods = list(u.modificadores_temporarios)
    if jogador:
        mods.extend(jogador.modificadores())
    return MotorModificadores.aplicar(getattr(u,nome),nome,mods,'unidade',
                                      {'tags':UNIDADES[u.tipo].get('tags',[])})


def defesa(jogo,u,fortificada=None):
    base = atributo(jogo,u,'defesa')
    terreno = jogo.mundo.terreno(u.x,u.y)
    bonus = 0.10 if terreno == 'Neve' else 0.0
    if u.fortificada if fortificada is None else fortificada:
        bonus += 0.25
    cidade = jogo.cidade_em(u.x,u.y)
    if cidade and cidade.dono_id == u.dono_id:
        bonus += 0.20
        if 'Muralha' in cidade.construcoes:
            bonus += 0.20
    return max(1,base*(1+bonus))


def dano(forca, defesa_alvo):
    if forca <= 0:
        return 0
    return max(10,min(60,round(30*forca/max(1,defesa_alvo))))


def forca_efetiva(jogo,u):
    return atributo(jogo,u,'forca')*(0.5+0.5*max(0,u.vida)/max(1,u.vida_max))


def _danos(jogo,a,b):
    golpe=dano(forca_efetiva(jogo,a),defesa(jogo,b))
    contra=0
    if not a_distancia(a) and pode_atacar(b):
        contra=dano(forca_efetiva(jogo,b),defesa(jogo,a,False))
    return golpe,contra


def prever(jogo,a,b):
    """Estimativa central, sem consumo de RNG."""
    ok,motivo=verificar(jogo,a,b)
    if not ok: return None,motivo
    golpe,contra=_danos(jogo,a,b)
    return (min(b.vida,golpe),min(a.vida,contra)),''


def variar_dano(dano_base,rng):
    if not dano_base: return 0
    return max(1,round(dano_base*rng.uniform(0.8,1.2)))


def rotulo(jogo,u):
    dono=jogo.jogador_por_id(u.dono_id)
    nome=dono.nome if dono.tipo=='cidade_estado' else dono.civilizacao
    return f'{u.tipo} ({nome})'


def eliminar(jogo,u):
    # Uma embarcação destruída não deixa passageiros em água.
    for carga in list(u.carga):
        eliminar(jogo,carga)
    jogo._remover_unidade(u)


def executar(jogo,a,b):
    resultado,motivo = prever(jogo,a,b)
    if resultado is None:
        return False,motivo
    humano=jogo.jogador_humano.id
    sonoro=humano in (a.dono_id,b.dono_id)
    if sonoro:
        import audio
        audio.combate(jogo,a)
    golpe_base,contra_base=_danos(jogo,a,b)
    golpe=min(b.vida,variar_dano(golpe_base,jogo.random))
    contra=min(a.vida,variar_dano(contra_base,jogo.random))
    vida_a,vida_b=a.vida,b.vida
    aid,bid = a.id,b.id
    a.movimento = 0
    a.fortificada = False
    a.cancelar_rota()
    b.vida -= golpe
    if golpe and b.rota: b.cancelar_rota()
    if golpe and getattr(b,'automatizada',False):
        b.automatizada=False
        texto_auto=True
    else: texto_auto=False
    a.vida -= contra
    if a.vida > 0:
        a.experiencia += 2
    if b.vida > 0 and contra:
        b.experiencia += 1
    texto=f'Atacante: {rotulo(jogo,a)}. Defensor: {rotulo(jogo,b)}. Dano ao defensor: {golpe} PV. Contra-ataque: {contra} PV.'
    if texto_auto: texto+=' Automação do defensor interrompida.'
    baixas = []
    for u in (a,b):
        if u.vida <= 0:
            baixas.append(u.id)
            texto += f' {rotulo(jogo,u)} eliminado.'
            eliminar(jogo,u)
    jogo.eventos.emitir(ON_COMBAT_END,jogo.turno,atacante_id=aid,defensor_id=bid,
                        dano=golpe,retaliacao=contra,baixas=baixas,
                        atacante_dono=a.dono_id,defensor_dono=b.dono_id,
                        atacante_tipo=a.tipo,defensor_tipo=b.tipo,
                        atacante_pv_antes=vida_a,defensor_pv_antes=vida_b,
                        atacante_pv_depois=max(0,a.vida),defensor_pv_depois=max(0,b.vida))
    jogo.atualizar_visibilidade_todos()
    jogo.efeito_batalha={'x':b.x,'y':b.y,'ate':__import__('pygame').time.get_ticks()+520,'distancia':a_distancia(a)}
    humano=jogo.jogador_humano.id
    if sonoro and b.id in baixas: _som('vitoria_combate' if a.dono_id==humano else 'derrota_combate')
    elif sonoro and a.id in baixas: _som('derrota_combate' if a.dono_id==humano else 'vitoria_combate')
    if jogo.jogador_humano.id in (a.dono_id,b.dono_id):
        if hasattr(jogo,'adicionar_notificacao_combate'):
            jogo.adicionar_notificacao_combate(texto,a.tipo,b.tipo)
        else: jogo.adicionar_notificacao(texto)
    return True,texto


def curar_unidades(jogador):
    for u in jogador.unidades:
        if (u.vida > 0 and not u.esta_embarcada and u.fortificada
                and u.movimento >= u.movimento_max-1e-9):
            u.vida = min(u.vida_max,u.vida+CURA_REPOUSO)


def atacar_alvo_ia(jogo,jogador,u):
    if not pode_atacar(u) or u.movimento <= 0:
        return False
    candidatos = []
    for b in jogo.unidades:
        if b is u or b.dono_id == u.dono_id or distancia(u,b,getattr(jogo,'mundo',None))>u.alcance:
            continue
        resultado,_ = prever(jogo,u,b)
        if resultado is None:
            continue
        golpe,contra = resultado
        # Prioriza baixas e dano líquido; evita sacrifícios sem benefício.
        score = (60 if golpe>=b.vida else 0) + golpe-contra
        if contra>=u.vida:
            score -= 70
        candidatos.append((score,str(b.id),b))
    if not candidatos:
        return False
    score,_,b = max(candidatos,key=lambda x:(x[0],x[1]))
    if score < 0:
        return False
    return executar(jogo,u,b)[0]


def limpar_acampamento(jogo,u,camp):
    if not camp.ativo or not hostis(jogo,u.dono_id,camp.dono_id):
        return False,'Acampamento indisponível.'
    if not pode_atacar(u) or a_distancia(u) or u.dominio!='terra' or u.movimento<=0:
        return False,'Use uma unidade terrestre corpo a corpo com movimento.'
    if distancia(u,camp,getattr(jogo,'mundo',None))>1:
        return False,'Aproxime a unidade do acampamento.'
    if (camp.x,camp.y) not in jogo.jogador_por_id(u.dono_id).visivel:
        return False,'Acampamento fora da visão.'
    if any(b.dono_id!=u.dono_id for b in jogo.unidades_em(camp.x,camp.y)):
        return False,'Derrote a unidade que ocupa o acampamento.'
    camp.ativo=False
    u.movimento=0
    u.fortificada=False
    u.cancelar_rota()
    jogador=jogo.jogador_por_id(u.dono_id)
    premio=jogo.random.choice(('ouro','ouro','mapa','ciencia','nada'))
    if premio=='ouro':
        valor=jogo.random.randint(8,22); jogador.ouro+=valor; retorno=f'Encontrado um tesouro de {valor} ouro.'
    elif premio=='ciencia':
        valor=jogo.random.randint(5,12); jogador.ciencia+=valor; retorno=f'Conhecimentos recuperados: +{valor} ciência.'
    elif premio=='mapa':
        raio=4
        jogador.explorado.update((x,y) for y in range(max(0,camp.y-raio),min(jogo.mundo.altura,camp.y+raio+1))
                                 for x in range(max(0,camp.x-raio),min(jogo.mundo.largura,camp.x+raio+1)))
        retorno='Mapas da região foram encontrados.'
    else: retorno='O acampamento estava abandonado e não havia espólio.'
    texto=f'Acampamento bárbaro desativado. {retorno}'
    jogo.eventos.emitir(ON_COMBAT_END,jogo.turno,atacante_id=u.id,acampamento_id=camp.id)
    if u.dono_id==jogo.jogador_humano.id:
        jogo.adicionar_notificacao(texto)
        import audio
        audio.combate(jogo,u)
        _som('vitoria_combate')
    return True,texto
