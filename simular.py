"""Simulação de partidas com motor real e SDL dummy (sem janela)."""
import argparse
import csv
import json
import os
from pathlib import Path
import statistics
import tempfile
import time
import traceback

# Configurar antes de importar Pygame. Não altera o jogo normal.
os.environ.setdefault('PYGAME_HIDE_SUPPORT_PROMPT','1')
os.environ['SDL_VIDEODRIVER']='dummy'
os.environ['SDL_AUDIODRIVER']='dummy'

from data import CORES_JOGADOR, CIVILIZACOES, DIFICULDADES, limite_oponentes_mapa
import auditoria
import diplomacy
import diplomatic_offers
import government
import policy
import religion
import research
import trade
import diario


def configuracao(seed,turnos=100,cpus=3,mapa=36,dificuldade='Padrão'):
    cor=next(iter(CORES_JOGADOR))
    return dict(seed=seed,largura_mapa=mapa,altura_mapa=mapa,
                percentuais={'Grama':40,'Água':30,'Montanha':10,'Deserto':10,'Neve':10},
                civilizacao=next(iter(CIVILIZACOES)),nome_cor_jogador=cor,cor_jogador=CORES_JOGADOR[cor],
                numero_cpus=cpus,dificuldade=dificuldade,densidade_rios='Médio',
                densidade_florestas='Média',
                densidade_cidades_estado='Média',densidade_barbaros='Médio',limite_turnos=turnos)


def piloto(jogo):
    """Ações automáticas do jogador de referência, mantendo humano=True.
    Não é competição simétrica: o jogador de referência age primeiro
    e o piloto não declara guerras ofensivas."""
    from ai import ControladorIA
    j=jogo.jogador_humano
    research.escolher_ia(j,jogo)
    government.escolher_ia(jogo,j,automatizado=True)
    policy.escolher_ia(jogo,j,automatizado=True)
    diplomatic_offers.piloto(jogo)
    # Consentimento explícito do piloto, nunca concedido no jogo normal.
    for outro in jogo.jogadores:
        if not diplomacy.conhecidos(j,outro) or diplomacy.em_guerra(j,outro): continue
        if diplomacy.fronteiras_abertas(j,outro): continue
        if outro.humor_com(j.uid)<diplomacy.HUMOR_ACORDO and j.ouro>=30:
            diplomacy.presentear(jogo,j,outro)
        diplomacy.propor_fronteiras(jogo,j,outro)
    trade.processar_cpu(jogo,[j],automatizado=True)
    religion.processar_cpu(jogo,[j],automatizado=True)
    ControladorIA(j.id).jogar_turno(jogo,j)


def _json(path,dados):
    path.write_text(json.dumps(dados,ensure_ascii=False,indent=2),encoding='utf-8')


def _csv(path,linhas):
    with path.open('w',encoding='utf-8-sig',newline='') as arq:
        if linhas:
            escritor=csv.DictWriter(arq,fieldnames=list(linhas[0]))
            escritor.writeheader()
            escritor.writerows(linhas)


def executar(config,pasta,checkpoint=0):
    import pygame
    from game import Jogo
    from savegame import salvar_jogo
    from turn_manager import sequencia_proximo_turno
    if config['limite_turnos']<1 or checkpoint<0:
        raise ValueError('Simulação requer limite positivo e checkpoint não negativo.')
    pasta=Path(pasta)
    pasta.mkdir(parents=True,exist_ok=False)
    eventos=[]; metricas=[]; falhas=[]; tempos=[]; verificacoes=[]
    def ouvir(e):
        eventos.append({'tipo':e.tipo,'turno':e.turno,'dados':e.dados})
    def auditar(jogo):
        for erro in auditoria.verificar(jogo):
            falhas.append({'turno':jogo.turno,'erro':erro})
    inicio=time.perf_counter()
    jogo=None
    erro_execucao=None
    try:
        pygame.init()
        tela=pygame.display.set_mode((1100,720))
        jogo=Jogo(tela,config)
        # Captura eventos iniciais que já ocorreram e todos os próximos via wildcard.
        for e in jogo.eventos.historico: ouvir(e)
        jogo.eventos.registrar('*',ouvir)
        auditar(jogo)
        metricas.extend(auditoria.medir(jogo,0))
        for _ in range(config['limite_turnos']):
            if jogo.resultado_partida is not None: break
            atual=jogo.turno
            t=time.perf_counter()
            jogo.modal=None
            piloto(jogo)
            for _etapa in sequencia_proximo_turno(jogo):
                pass
            tempo=time.perf_counter()-t
            tempos.append(tempo)
            metricas.extend(auditoria.medir(jogo,atual,tempo))
            auditar(jogo)
            # Descarta estado visual transitório, não eventos nem dados do motor.
            jogo.modal=None
            # O piloto lê os avisos, sem apagar o diário persistente.
            diario.marcar_todos(jogo)
            jogo.saudacoes_pendentes.clear()
            jogo._mensagens_processamento_turno.clear()
            if checkpoint and atual%checkpoint==0:
                # Nunca usa tlc_civ_save.json do jogador.
                with tempfile.TemporaryDirectory() as tmp:
                    caminho=str(Path(tmp)/'checkpoint.json')
                    antes=auditoria.estado_comparavel(jogo)
                    salvar_jogo(jogo,caminho)
                    recarregado=Jogo.carregar_salvo(tela,caminho)
                    depois=auditoria.estado_comparavel(recarregado)
                    diferentes=[k for k in antes if antes[k]!=depois[k]]
                    verificacoes.append({'turno':atual,'igual':not diferentes,'campos_diferentes':diferentes})
                    for k in diferentes:
                        falhas.append({'turno':atual,'erro':'Save/load divergente: '+k})
                    auditar(recarregado)
                # Continua a partida original; verificação não interfere na trajetória.
            if jogo.resultado_partida is not None: break
        if jogo.resultado_partida is None:
            falhas.append({'turno':jogo.turno,'erro':'Sem resultado ao fim do limite de simulação'})
    except Exception:
        erro_execucao=traceback.format_exc()
        falhas.append({'turno':getattr(jogo,'turno',None),'erro':'Exceção durante simulação'})
    finally:
        pygame.quit()
    resumo=dict(configuracao=config,resultado=getattr(jogo,'resultado_partida',None),
                turnos_concluidos=len(tempos),segundos_total=round(time.perf_counter()-inicio,6),
                segundos_medio_turno=round(statistics.mean(tempos),6) if tempos else None,
                segundos_mediano_turno=round(statistics.median(tempos),6) if tempos else None,
                segundos_max_turno=round(max(tempos),6) if tempos else None,
                eventos=auditoria.resumo_eventos(eventos),falhas=falhas,save_load=verificacoes,
                excecao=erro_execucao,ok=not falhas)
    _csv(pasta/'metricas.csv',metricas)
    _json(pasta/'eventos.json',eventos)
    _json(pasta/'resumo.json',resumo)
    return resumo


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--seeds',nargs='+',type=int,default=[12345])
    parser.add_argument('--turnos',type=int,default=100)
    parser.add_argument('--cpus',type=int,choices=range(10),default=3)
    parser.add_argument('--mapa',type=int,choices=[36,72,144,288],default=36)
    parser.add_argument('--dificuldade',choices=list(DIFICULDADES),default='Padrão')
    parser.add_argument('--checkpoint',type=int,default=0,help='Verifica save/load a cada N turnos; 0 desativa')
    parser.add_argument('--saida',type=Path,default=Path('auditorias')/time.strftime('%Y%m%d-%H%M%S'))
    args=parser.parse_args()
    if args.turnos<1 or args.checkpoint<0 or len(args.seeds)!=len(set(args.seeds)):
        parser.error('Turnos >=1, checkpoint >=0 e seeds únicas são obrigatórios.')
    if args.cpus>limite_oponentes_mapa(args.mapa):
        parser.error(f'O mapa {args.mapa} aceita no máximo {limite_oponentes_mapa(args.mapa)} CPUs.')
    args.saida.mkdir(parents=True,exist_ok=False)
    resultados=[]
    for seed in args.seeds:
        resumo=executar(configuracao(seed,args.turnos,args.cpus,args.mapa,args.dificuldade),
                        args.saida/f'seed-{seed}',args.checkpoint)
        resultados.append(resumo)
        r=resumo['resultado'] or {}
        print(f'Seed {seed}: {resumo["turnos_concluidos"]} turnos | '
              f'{r.get("motivo","sem resultado")} | {len(resumo["falhas"])} falha(s) | '
              f'{resumo["segundos_total"]:.2f}s',flush=True)
    _json(args.saida/'lote.json',resultados)
    print(f'Relatórios em {args.saida}',flush=True)
    return 0 if all(r['ok'] for r in resultados) else 1


if __name__=='__main__':
    raise SystemExit(main())
