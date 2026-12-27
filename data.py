CORES_JOGADOR = {
    'Azul': (55, 105, 205),
    'Vermelho': (190, 65, 65),
    'Verde': (65, 150, 85),
    'Roxo': (135, 75, 180),
    'Laranja': (220, 130, 45),
    'Ciano': (45, 165, 175),
    'Amarelo': (205, 170, 45),
    'Rosa': (195, 85, 135),
    'Marrom': (135, 90, 55),
    'Turquesa': (35, 145, 130),
}

DIFICULDADES = {
    'Fácil': {
        'multiplicador_barbaros': 0.55,
        'turno_agressividade_barbaros': 40,
        'forca_barbara': 5, 'defesa_barbara': 5, 'limite_barbaros_medio': 1,
        'descricao_ia':'Iniciante: perde oportunidades e às vezes escolhe alternativas fracas.',
    },
    'Padrão': {
        'multiplicador_barbaros': 1.0,
        'turno_agressividade_barbaros': 30,
        'forca_barbara': 7, 'defesa_barbara': 6, 'limite_barbaros_medio': 2,
        'descricao_ia':'Competente: aproveita a maioria das oportunidades, mas não todas.',
    },
    'Difícil': {
        'multiplicador_barbaros': 1.8,
        'turno_agressividade_barbaros': 20,
        'forca_barbara': 10, 'defesa_barbara': 8, 'limite_barbaros_medio': 3,
        'descricao_ia':'Especialista: usa consistentemente a melhor opção que conhece.',
    },
}

CIVILIZACOES = {
    'Romanos': {
        'nome': 'Romanos', 'descricao': 'Civilização base preparada para bônus e conteúdo exclusivo.',
        'unidade_especial': None, 'construcao_especial': None, 'modificadores': [], 'desbloqueios': [],
        'lideres_m': ['Marcus', 'Lucius', 'Gaius'], 'lideres_f': ['Livia', 'Julia', 'Claudia'],
        'cidades': ['Roma', 'Ravena', 'Pompeia', 'Óstia', 'Verona', 'Capua', 'Aquileia', 'Mediolano'],
        'saudacao': 'Roma reconhece sua presença. Que nossas fronteiras tragam ordem, prosperidade e respeito mútuo.',
    },
    'Egípcios': {
        'nome': 'Egípcios', 'descricao': 'Civilização base preparada para bônus e conteúdo exclusivo.',
        'unidade_especial': None, 'construcao_especial': None, 'modificadores': [], 'desbloqueios': [],
        'lideres_m': ['Amenhotep', 'Ramsés', 'Tutemés'], 'lideres_f': ['Nefertari', 'Hatshepsut', 'Cleópatra'],
        'cidades': ['Mênfis', 'Tebas', 'Alexandria', 'Heliópolis', 'Abidos', 'Elefantina', 'Saís', 'Edfu'],
        'saudacao': 'As margens do Nilo saúdam seu povo. Que o tempo julgue se seremos parceiros ou rivais.',
    },
    'Gregos': {
        'nome': 'Gregos', 'descricao': 'Civilização base preparada para bônus e conteúdo exclusivo.',
        'unidade_especial': None, 'construcao_especial': None, 'modificadores': [], 'desbloqueios': [],
        'lideres_m': ['Alexandros', 'Péricles', 'Leônidas'], 'lideres_f': ['Aspásia', 'Gorgo', 'Hipátia'],
        'cidades': ['Atenas', 'Corinto', 'Argos', 'Tebas', 'Mileto', 'Delfos', 'Rodes', 'Siracusa'],
        'saudacao': 'Os helenos lhe oferecem palavras antes de lanças. Que a razão conduza nosso primeiro encontro.',
    },
    'Persas': {
        'nome': 'Persas', 'descricao': 'Civilização base preparada para bônus e conteúdo exclusivo.',
        'unidade_especial': None, 'construcao_especial': None, 'modificadores': [], 'desbloqueios': [],
        'lideres_m': ['Ciro', 'Dario', 'Xerxes'], 'lideres_f': ['Atossa', 'Parysatis', 'Amestris'],
        'cidades': ['Persépolis', 'Susa', 'Pasárgada', 'Ecbátana', 'Sardes', 'Babilônia', 'Nínive', 'Bactra'],
        'saudacao': 'O Grande Reino observa sua civilização com interesse. Que nossas estradas conduzam a bons acordos.',
    },
    'Fenícios': {
        'nome': 'Fenícios', 'descricao': 'Civilização base preparada para bônus e conteúdo exclusivo.',
        'unidade_especial': None, 'construcao_especial': None, 'modificadores': [], 'desbloqueios': [],
        'lideres_m': ['Hiram', 'Mattã', 'Baal-Eser'], 'lideres_f': ['Elissa', 'Astarté', 'Batnoam'],
        'cidades': ['Tiro', 'Sídon', 'Biblos', 'Arados', 'Berito', 'Cartago', 'Útica', 'Gades'],
        'saudacao': 'Nossos mercadores já ouviram falar de seu povo. Talvez o mar leve riquezas entre nós.',
    },
    'Celtas': {
        'nome': 'Celtas', 'descricao': 'Civilização base preparada para bônus e conteúdo exclusivo.',
        'unidade_especial': None, 'construcao_especial': None, 'modificadores': [], 'desbloqueios': [],
        'lideres_m': ['Brennos', 'Vercingetórix', 'Catuvolco'], 'lideres_f': ['Boudica', 'Cartimandua', 'Chiomara'],
        'cidades': ['Bibracte', 'Avaricum', 'Gergóvia', 'Camuloduno', 'Lugduno', 'Lutetia', 'Segóvia', 'Nemetocena'],
        'saudacao': 'Seu povo entrou em nossas histórias. Mostre honra, e talvez nossos clãs caminhem em paz.',
    },
    'Chineses': {
        'nome':'Chineses','descricao':'Civilização base preparada para bônus e conteúdo exclusivo.',
        'unidade_especial':None,'construcao_especial':None,'modificadores':[],'desbloqueios':[],
        'lideres_m':['Qin Shi Huang','Han Wudi','Yongle'],'lideres_f':['Wu Zetian','Lü Zhi','Ban Zhao'],
        'cidades':['Chang’an','Luoyang','Nanquim','Pequim','Hangzhou','Kaifeng','Chengdu','Guangzhou'],
        'saudacao':'O Reino do Meio reconhece seus emissários. Harmonia e prudência decidirão nosso futuro.',
    },
    'Indianos': {
        'nome':'Indianos','descricao':'Civilização base preparada para bônus e conteúdo exclusivo.',
        'unidade_especial':None,'construcao_especial':None,'modificadores':[],'desbloqueios':[],
        'lideres_m':['Chandragupta','Ashoka','Akbar'],'lideres_f':['Razia','Nur Jahan','Ahilyabai'],
        'cidades':['Pataliputra','Deli','Varanasi','Ujjain','Agra','Jaipur','Madurai','Calcutá'],
        'saudacao':'Nossas cidades recebem sua comitiva. Que conhecimento, comércio e respeito floresçam entre nós.',
    },
    'Japoneses': {
        'nome':'Japoneses','descricao':'Civilização base preparada para bônus e conteúdo exclusivo.',
        'unidade_especial':None,'construcao_especial':None,'modificadores':[],'desbloqueios':[],
        'lideres_m':['Jimmu','Tokugawa','Meiji'],'lideres_f':['Suiko','Kōken','Masako'],
        'cidades':['Quioto','Edo','Nara','Osaka','Kamakura','Sakai','Hiroshima','Sendai'],
        'saudacao':'As ilhas do sol nascente observam seu povo. Disciplina e honra orientarão nossas relações.',
    },
    'Astecas': {
        'nome':'Astecas','descricao':'Civilização base preparada para bônus e conteúdo exclusivo.',
        'unidade_especial':None,'construcao_especial':None,'modificadores':[],'desbloqueios':[],
        'lideres_m':['Acamapichtli','Itzcóatl','Montezuma'],'lideres_f':['Atotoztli','Ilancuéitl','Miahuaxíhuatl'],
        'cidades':['Tenochtitlán','Texcoco','Tlacopan','Tlatelolco','Cholula','Azcapotzalco','Xochimilco','Coyoacán'],
        'saudacao':'Tenochtitlán ouviu falar de suas façanhas. Demonstre força e talvez nossos povos prosperem juntos.',
    },
}

LIDERES_GENERICOS_M = ['Adrian', 'Dorian', 'Leon']
LIDERES_GENERICOS_F = ['Helena', 'Mira', 'Selene']

CIDADES_ESTADO = [
    'Esparta', 'Tiro', 'Samarcanda', 'Veneza', 'Genebra', 'Zanzibar',
    'Mohenjo-Daro', 'Ur', 'Jerusalém', 'Ragusa', 'Kabul', 'La Venta',
    'Nan Madol', 'Valeta', 'Fez', 'Cartum', 'Singapura', 'Hong Kong',
]

SAUDACOES_CIDADES_ESTADO = [
    'Saudações de {nome}. Somos uma cidade livre e observaremos com atenção suas escolhas.',
    '{nome} reconhece seus emissários. Comércio e amizade podem ser úteis a ambos.',
    'Os portões de {nome} estão abertos ao diálogo. Nossa independência, porém, é preciosa.',
]

CORES_CIDADE_ESTADO = [
    (155, 145, 75), (120, 145, 165), (150, 105, 145), (105, 155, 135),
    (165, 120, 85), (125, 125, 155),
]
COR_BARBAROS = (95, 55, 50)

DENSIDADES_CIDADES_ESTADO = {'Poucas': 1.5, 'Média': 3.0, 'Muitas': 5.0}
DENSIDADES_BARBAROS = {'Poucos': 1.0, 'Médio': 1.5, 'Muitos': 2.5}
DENSIDADES_FLORESTAS = {'Poucas': 0.10, 'Média': 0.20, 'Muitas': 0.32}

def limite_oponentes_mapa(tamanho):
    return 3 if tamanho<=36 else 5 if tamanho<=72 else 7 if tamanho<=144 else 9

# Quantidade fixa de Guerreiros por acampamento conforme o perfil escolhido.
GUERREIROS_POR_ACAMPAMENTO = {'Poucos': 1, 'Médio': 3, 'Muitos': 5}


ERAS = ['Antiga', 'Medieval', 'Renascentista', 'Industrial', 'Contemporânea']

EQUIVALENCIAS_ERAS = {
    'Antiga': 'Antiga', 'Clássica': 'Antiga',
    'Medieval': 'Medieval', 'Renascimento': 'Renascentista', 'Renascentista': 'Renascentista',
    'Industrial': 'Industrial', 'Moderna': 'Contemporânea',
    'Atômica': 'Contemporânea', 'Informação': 'Contemporânea', 'Contemporânea': 'Contemporânea',
}

def normalizar_era(era):
    """Converte as oito eras legadas para a progressão compacta de cinco eras."""
    return EQUIVALENCIAS_ERAS.get(era, 'Antiga')

# Ícones Unicode: permanecem independentes de sprites/PNG.
UNIDADES = {
    'Colono': {
        'nome': 'Colono', 'sigla': 'ST', 'letra': 'S', 'marcador': 'S+', 'icone': '⚑', 'movimento': 1, 'dominio': 'terra',
        'custo_producao': 14, 'tecnologia': None, 'era': 'Antiga',
        'requisitos': [{'tipo': 'populacao', 'minimo': 2}],
        'populacao_min': 2, 'consome_populacao': 1, 'melhorias_max': 0,
        'capacidade_transporte': 0,
        'forca': 0, 'defesa': 2, 'vida_max': 100, 'alcance': 0, 'classe': 'civil',
        'tags': ['civil', 'terrestre', 'expansao', 'antiga'], 'manutencao_ouro': 0,
        'obsolescencia': {'substituido_por': None, 'tecnologia': None},
    },
    'Guerreiro': {
        'nome': 'Guerreiro', 'sigla': 'WA', 'letra': 'W', 'marcador': 'W*', 'icone': '⚔', 'movimento': 1, 'dominio': 'terra',
        'custo_producao': 12, 'tecnologia': None, 'era': 'Antiga',
        'requisitos': [],
        'populacao_min': 0, 'consome_populacao': 0, 'melhorias_max': 0,
        'capacidade_transporte': 0,
        'forca': 10, 'defesa': 8, 'vida_max': 100, 'alcance': 1, 'classe': 'corpo_a_corpo',
        'tags': ['militar', 'terrestre', 'corpo_a_corpo', 'antiga'], 'manutencao_ouro': 0,
        'obsolescencia': {'substituido_por': None, 'tecnologia': None},
    },
    'Trabalhador': {
        'nome': 'Trabalhador', 'sigla': 'WK', 'letra': 'W', 'marcador': 'W#', 'icone': '⚒', 'movimento': 1, 'dominio': 'terra',
        'custo_producao': 10, 'tecnologia': None, 'era': 'Antiga',
        'requisitos': [],
        'populacao_min': 0, 'consome_populacao': 0, 'melhorias_max': 3,
        'capacidade_transporte': 0,
        'forca': 0, 'defesa': 3, 'vida_max': 100, 'alcance': 0, 'classe': 'civil',
        'tags': ['civil', 'terrestre', 'trabalho', 'antiga'], 'manutencao_ouro': 0,
        'obsolescencia': {'substituido_por': None, 'tecnologia': None},
    },
    'Galé': {
        'nome': 'Galé', 'sigla': 'GA', 'letra': 'G', 'marcador': 'G~', 'icone': '⛵', 'movimento': 3, 'dominio': 'mar_raso',
        'custo_producao': 16, 'tecnologia': 'Navegação', 'era': 'Antiga',
        'requisitos': [{'tipo': 'costeira'}],
        'populacao_min': 0, 'consome_populacao': 0, 'melhorias_max': 0,
        'capacidade_transporte': 1,
        'forca': 8, 'defesa': 7, 'vida_max': 100, 'alcance': 1, 'classe': 'naval',
        'tags': ['militar', 'naval', 'transporte', 'trabalho_naval', 'antiga'], 'manutencao_ouro': 0,
        'obsolescencia': {'substituido_por': None, 'tecnologia': None},
        'transporta_dominios': ['terra'],
    },
    "Batedor": {"nome":"Batedor","sigla":"BD","letra":"B","marcador":"B*","icone":"B","movimento":2,"dominio":"terra","custo_producao":8,"tecnologia":"Reconhecimento","era":"Antiga","requisitos":[],"populacao_min":0,"consome_populacao":0,"melhorias_max":0,"capacidade_transporte":0,"forca":3,"defesa":4,"vida_max":100,"alcance":0,"classe":"reconhecimento","tags":["militar","terrestre","reconhecimento","antiga"],"manutencao_ouro":0,"obsolescencia":{"substituido_por":None,"tecnologia":None}},
    "Lanceiro": {"nome":"Lanceiro","sigla":"LA","letra":"L","marcador":"L*","icone":"L","movimento":1,"dominio":"terra","custo_producao":18,"tecnologia":"Metalurgia","era":"Antiga","requisitos":[],"populacao_min":0,"consome_populacao":0,"melhorias_max":0,"capacidade_transporte":0,"forca":14,"defesa":12,"vida_max":100,"alcance":1,"classe":"corpo_a_corpo","tags":["militar","terrestre","corpo_a_corpo","antiga"],"manutencao_ouro":0,"obsolescencia":{"substituido_por":None,"tecnologia":None}},
    "Arqueiro": {"nome":"Arqueiro","sigla":"AR","letra":"A","marcador":"A*","icone":"A","movimento":1,"dominio":"terra","custo_producao":18,"tecnologia":"Arco e Flecha","era":"Antiga","requisitos":[],"populacao_min":0,"consome_populacao":0,"melhorias_max":0,"capacidade_transporte":0,"forca":12,"defesa":5,"vida_max":100,"alcance":2,"classe":"distancia","tags":["militar","terrestre","distancia","antiga"],"manutencao_ouro":0,"obsolescencia":{"substituido_por":None,"tecnologia":None}},
}

UNIDADES['Guerreiro Bárbaro'] = dict(UNIDADES['Guerreiro'], nome='Guerreiro Bárbaro',
    sigla='GB', marcador='B!', forca=7, defesa=6, somente_barbaros=True,
    sprite='Guerreiro', tags=['militar','terrestre','corpo_a_corpo','antiga','barbaro'])
# Caminho de modernização independente de obsolescência: Guerreiro barato continua treinável.
UNIDADES['Guerreiro']['modernizacao']={'destino':'Lanceiro','tecnologia':'Metalurgia','custo_ouro':15}

UNIDADES.update({
    'Cavalaria': {'nome':'Cavalaria','sigla':'CV','letra':'C','marcador':'C*','icone':'C','movimento':2,'dominio':'terra',
        'custo_producao':24,'tecnologia':'Montaria','era':'Antiga','requisitos':[],'populacao_min':0,
        'consome_populacao':0,'melhorias_max':0,'capacidade_transporte':0,'forca':17,'defesa':10,
        'vida_max':100,'alcance':1,'classe':'cavalaria','tags':['militar','terrestre','cavalaria','mobilidade','antiga'],
        'manutencao_ouro':1,'obsolescencia':{'substituido_por':None,'tecnologia':None}},
    'Espadachim': {'nome':'Espadachim','sigla':'ES','letra':'E','marcador':'E*','icone':'E','movimento':1,'dominio':'terra',
        'custo_producao':28,'tecnologia':'Táticas Militares','era':'Antiga','requisitos':[],'populacao_min':0,
        'consome_populacao':0,'melhorias_max':0,'capacidade_transporte':0,'forca':19,'defesa':15,
        'vida_max':100,'alcance':1,'classe':'corpo_a_corpo','tags':['militar','terrestre','corpo_a_corpo','antiga'],
        'manutencao_ouro':1,'obsolescencia':{'substituido_por':None,'tecnologia':None}},
    'Catapulta': {'nome':'Catapulta','sigla':'CA','letra':'C','marcador':'C#','icone':'C','movimento':1,'dominio':'terra',
        'custo_producao':30,'tecnologia':'Engenharia','era':'Antiga','requisitos':[],'populacao_min':0,
        'consome_populacao':0,'melhorias_max':0,'capacidade_transporte':0,'forca':17,'defesa':5,
        'vida_max':100,'alcance':2,'classe':'cerco','tags':['militar','terrestre','distancia','cerco','antiga'],
        'manutencao_ouro':1,'obsolescencia':{'substituido_por':None,'tecnologia':None}},
    'Trirreme': {'nome':'Trirreme','sigla':'TR','letra':'T','marcador':'T~','icone':'T','movimento':4,'dominio':'mar_raso',
        'custo_producao':26,'tecnologia':'Construção Naval','era':'Antiga','requisitos':[{'tipo':'costeira'}],
        'populacao_min':0,'consome_populacao':0,'melhorias_max':0,'capacidade_transporte':1,'forca':14,'defesa':12,
        'vida_max':100,'alcance':1,'classe':'naval','tags':['militar','naval','transporte','antiga'],
        'manutencao_ouro':1,'obsolescencia':{'substituido_por':None,'tecnologia':None},'transporta_dominios':['terra']},
})
UNIDADES['Trirreme']['tags'].append('trabalho_naval')
for _nome in ('Cavalaria','Espadachim','Catapulta','Trirreme'):
    UNIDADES[_nome]['arte_procedural']=True
UNIDADES['Lanceiro']['modernizacao']={'destino':'Espadachim','tecnologia':'Táticas Militares','custo_ouro':20}
UNIDADES['Galé']['modernizacao']={'destino':'Trirreme','tecnologia':'Construção Naval','custo_ouro':20}
UNIDADES['Galé']['obsolescencia']={'substituido_por':'Trirreme','tecnologia':'Construção Naval'}

CONSTRUCOES = {
    'Monumento': {'nome':'Monumento','arte_procedural':True,'sigla':'MO','custo_producao':14,'tecnologia':None,'era':'Antiga',
                  'requisitos':[],'tags':['cidade','antiga','cultura'],'manutencao_ouro':0,
                  'obsolescencia':{'substituido_por':None,'tecnologia':None},'modificadores':[]},
    'Templo': {
        'nome': 'Templo', 'sigla': 'TP', 'custo_producao': 20,
        'tecnologia': 'Cerimonial', 'era': 'Antiga', 'requisitos': [],
        'tags': ['religiao', 'cidade', 'antiga'], 'manutencao_ouro': 0,
        'obsolescencia': {'substituido_por': None, 'tecnologia': None},
        'modificadores': [
            {'atributo': 'fe_por_turno', 'operacao': 'somar', 'valor': 1, 'escopo': 'cidade', 'duracao': None},
            {'atributo':'felicidade_por_turno','operacao':'somar','valor':1,'escopo':'cidade'}
        ],
    },
    'Muralha': {
        'nome': 'Muralha', 'sigla': 'MU', 'custo_producao': 16,
        'tecnologia': None, 'era': 'Antiga', 'requisitos': [],
        'tags': ['defesa', 'cidade', 'antiga'], 'manutencao_ouro': 0,
        'obsolescencia': {'substituido_por': None, 'tecnologia': None}, 'modificadores': [],
        'resistencia_bonus': 40, 'defesa_urbana': 5,
    },
    "Celeiro": {"nome":"Celeiro","sigla":"CE","custo_producao":16,"tecnologia":"Cerâmica","era":"Antiga","requisitos":[],"tags":["cidade","antiga","alimento"],"manutencao_ouro":0,"obsolescencia":{"substituido_por":None,"tecnologia":None},"modificadores":[{"atributo":"alimento_por_turno","operacao":"somar","valor":2,"escopo":"cidade","duracao":None}]},
    "Oficina": {"nome":"Oficina","sigla":"OF","custo_producao":20,"tecnologia":"Metalurgia","era":"Antiga","requisitos":[],"tags":["cidade","antiga","producao"],"manutencao_ouro":0,"obsolescencia":{"substituido_por":None,"tecnologia":None},"modificadores":[{"atributo":"producao_por_turno","operacao":"somar","valor":1,"escopo":"cidade","duracao":None}]},
    "Biblioteca": {"nome":"Biblioteca","sigla":"BI","custo_producao":24,"tecnologia":"Escrita","era":"Antiga","requisitos":[],"tags":["cidade","antiga","ciencia"],"manutencao_ouro":0,"obsolescencia":{"substituido_por":None,"tecnologia":None},"modificadores":[{"atributo":"ciencia_por_turno","operacao":"somar","valor":2,"escopo":"cidade","duracao":None}]},
    "Praça Pública": {"nome":"Praça Pública","sigla":"PP","sprite":"Mercado","custo_producao":18,"tecnologia":"Cerâmica","era":"Antiga","requisitos":[],"tags":["cidade","antiga","felicidade"],"manutencao_ouro":0,"obsolescencia":{"substituido_por":None,"tecnologia":None},"modificadores":[{"atributo":"felicidade_por_turno","operacao":"somar","valor":3,"escopo":"cidade"}]},
    "Mercado": {"nome":"Mercado","sigla":"ME","custo_producao":22,"tecnologia":"Comércio","era":"Antiga","requisitos":[],"tags":["cidade","antiga","ouro"],"manutencao_ouro":0,"obsolescencia":{"substituido_por":None,"tecnologia":None},"modificadores":[{"atributo":"ouro_por_turno","operacao":"somar","valor":2,"escopo":"cidade","duracao":None}]},
}

CONSTRUCOES.update({
    'Aqueduto': {'nome':'Aqueduto','sigla':'AQ','custo_producao':28,'tecnologia':'Alvenaria','era':'Antiga',
        'requisitos':[],'tags':['cidade','antiga','alimento','felicidade'],'manutencao_ouro':1,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'modificadores':[
            {'atributo':'alimento_por_turno','operacao':'somar','valor':1,'escopo':'cidade'},
            {'atributo':'felicidade_por_turno','operacao':'somar','valor':1,'escopo':'cidade'}]},
    'Academia': {'nome':'Academia','sigla':'AC','custo_producao':32,'tecnologia':'Filosofia','era':'Antiga',
        'requisitos':[{'tipo':'construcao','id':'Biblioteca'}],'tags':['cidade','antiga','ciencia'],'manutencao_ouro':1,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'modificadores':[
            {'atributo':'ciencia_por_turno','operacao':'somar','valor':3,'escopo':'cidade'}]},
    'Casa da Moeda': {'nome':'Casa da Moeda','sigla':'CM','custo_producao':30,'tecnologia':'Moeda','era':'Antiga',
        'requisitos':[{'tipo':'construcao','id':'Mercado'}],'tags':['cidade','antiga','ouro'],'manutencao_ouro':1,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'modificadores':[
            {'atributo':'ouro_por_turno','operacao':'somar','valor':3,'escopo':'cidade'}]},
    'Arena': {'nome':'Arena','sigla':'AR','custo_producao':26,'tecnologia':'Organização Cívica','era':'Antiga',
        'requisitos':[],'tags':['cidade','antiga','felicidade','cultura'],'manutencao_ouro':1,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'modificadores':[
            {'atributo':'felicidade_por_turno','operacao':'somar','valor':2,'escopo':'cidade'}]},
})
for _nome in ('Aqueduto','Academia','Casa da Moeda','Arena'):
    CONSTRUCOES[_nome]['arte_procedural']=True

TECNOLOGIAS = {
    'Conhecimento Inicial': {
        'nome': 'Conhecimento Inicial', 'era': 'Antiga', 'pre_requisitos': [],
        'custo_ciencia': 0, 'desbloqueia_unidades': [],
        'desbloqueia_construcoes': [], 'desbloqueios': [], 'requisitos': [], 'modificadores': [],
        'tags': ['inicial'],
    },
    # Núcleo da Era Antiga; custos iniciais sujeitos a balanceamento.
    'Agricultura': {
        'nome': 'Agricultura', 'era': 'Antiga', 'pre_requisitos': ['Conhecimento Inicial'],
        'custo_ciencia': 6, 'tags': ['agricultura'],
        'modificadores': [{'atributo': 'alimento_por_turno', 'operacao': 'somar', 'valor': 1, 'escopo': 'jogador'}],
    },
    'Navegação': {
        'nome': 'Navegação', 'era': 'Antiga', 'pre_requisitos': ['Conhecimento Inicial'],
        'custo_ciencia': 8, 'tags': ['naval'], 'desbloqueia_unidades': ['Galé'],
        'desbloqueios': [{'tipo': 'melhoria', 'id': 'Barco de Pesca'}],
    },
    'Cerimonial': {
        'nome': 'Cerimonial', 'era': 'Antiga', 'pre_requisitos': ['Conhecimento Inicial'],
        'custo_ciencia': 8, 'tags': ['religiao'], 'desbloqueia_construcoes': ['Templo'],
    },
    'Escrita': {
        'nome': 'Escrita', 'era': 'Antiga', 'pre_requisitos': ['Agricultura', 'Cerimonial'],
        'custo_ciencia': 12, 'tags': ['ciencia'], 'desbloqueia_construcoes': ['Biblioteca'],
        'modificadores': [{'atributo': 'ciencia_por_turno', 'operacao': 'somar', 'valor': 1, 'escopo': 'jogador'}],
    },
    'Organização Cívica': {
        'nome': 'Organização Cívica', 'era': 'Antiga', 'pre_requisitos': ['Escrita', 'Navegação'],
        'custo_ciencia': 18, 'tags': ['governo'],
        'modificadores': [{'atributo': 'ouro_por_turno', 'operacao': 'somar', 'valor': 1, 'escopo': 'jogador'}],
    },
    "Reconhecimento": {"nome":"Reconhecimento","era":"Antiga","pre_requisitos":["Conhecimento Inicial"],"custo_ciencia":6,"desbloqueia_unidades":["Batedor"],"tags":["antiga"]},
    "Cerâmica": {"nome":"Cerâmica","era":"Antiga","pre_requisitos":["Agricultura"],"custo_ciencia":10,"desbloqueia_construcoes":["Celeiro","Praça Pública"],"tags":["antiga"]},
    "Arco e Flecha": {"nome":"Arco e Flecha","era":"Antiga","pre_requisitos":["Reconhecimento"],"custo_ciencia":10,"desbloqueia_unidades":["Arqueiro"],"tags":["antiga"]},
    "Metalurgia": {"nome":"Metalurgia","era":"Antiga","pre_requisitos":["Cerâmica"],"custo_ciencia":14,"desbloqueios":[{"tipo":"unidade","id":"Lanceiro"},{"tipo":"construcao","id":"Oficina"},{"tipo":"melhoria","id":"Mina"}],"tags":["antiga"]},
    "Comércio": {"nome":"Comércio","era":"Antiga","pre_requisitos":["Escrita"],"custo_ciencia":14,"desbloqueia_construcoes":["Mercado"],"tags":["antiga"]},
}

TECNOLOGIAS.update({
    'Montaria': {'nome':'Montaria','era':'Antiga','pre_requisitos':['Agricultura','Reconhecimento'],
        'custo_ciencia':14,'desbloqueia_unidades':['Cavalaria'],'tags':['militar','mobilidade']},
    'Alvenaria': {'nome':'Alvenaria','era':'Antiga','pre_requisitos':['Cerâmica'],
        'custo_ciencia':16,'desbloqueia_construcoes':['Aqueduto'],'tags':['construcao','cidade']},
    'Filosofia': {'nome':'Filosofia','era':'Antiga','pre_requisitos':['Escrita','Cerimonial'],
        'custo_ciencia':18,'desbloqueia_construcoes':['Academia'],'tags':['ciencia','cultura']},
    'Moeda': {'nome':'Moeda','era':'Antiga','pre_requisitos':['Comércio','Organização Cívica'],
        'custo_ciencia':20,'desbloqueia_construcoes':['Casa da Moeda'],'tags':['economia','ouro']},
    'Construção Naval': {'nome':'Construção Naval','era':'Antiga','pre_requisitos':['Navegação','Metalurgia'],
        'custo_ciencia':20,'desbloqueia_unidades':['Trirreme'],'tags':['naval','militar']},
    'Táticas Militares': {'nome':'Táticas Militares','era':'Antiga',
        'pre_requisitos':['Organização Cívica','Metalurgia','Arco e Flecha'],'custo_ciencia':22,
        'desbloqueia_unidades':['Espadachim'],'tags':['militar']},
    'Engenharia': {'nome':'Engenharia','era':'Antiga','pre_requisitos':['Alvenaria','Táticas Militares'],
        'custo_ciencia':26,'desbloqueia_unidades':['Catapulta'],'tags':['construcao','militar','cerco']},
})
for _nome in ('Montaria','Alvenaria','Filosofia','Moeda','Construção Naval','Táticas Militares','Engenharia'):
    TECNOLOGIAS[_nome]['arte_procedural']=True

POLITICAS = {
    "Bem-estar cívico": {"nome":"Bem-estar cívico","tecnologia":"Cerâmica","icone":"felicidade","efeito":"+2 felicidade por cidade","descricao":"Reduz a instabilidade urbana.","modificadores":[{"atributo":"felicidade_por_turno","operacao":"somar","valor":2,"escopo":"jogador"}]},
    "Agrarismo": {"nome":"Agrarismo","tecnologia":"Agricultura","icone":"alimento","efeito":"+1 alimento por cidade/turno","descricao":"Favorece crescimento populacional.","modificadores":[{"atributo":"alimento_por_turno","operacao":"somar","valor":1,"escopo":"jogador"}]},
    "Artesanato": {"nome":"Artesanato","tecnologia":"Metalurgia","icone":"producao","efeito":"+1 produção por cidade/turno","descricao":"Acelera obras e formação de unidades.","modificadores":[{"atributo":"producao_por_turno","operacao":"somar","valor":1,"escopo":"jogador"}]},
    "Patrocínio do saber": {"nome":"Patrocínio do saber","tecnologia":"Escrita","icone":"ciencia","efeito":"+1 ciência por cidade/turno","descricao":"Favorece descobertas tecnológicas.","modificadores":[{"atributo":"ciencia_por_turno","operacao":"somar","valor":1,"escopo":"jogador"}]},
    "Mercantilismo": {"nome":"Mercantilismo","tecnologia":"Comércio","icone":"ouro","efeito":"+1 ouro por cidade/turno","descricao":"Fortalece o tesouro e as trocas.","modificadores":[{"atributo":"ouro_por_turno","operacao":"somar","valor":1,"escopo":"jogador"}]},
    "Tradição marcial": {"nome":"Tradição marcial","tecnologia":"Arco e Flecha","icone":"lealdade","efeito":"+2 força e +1 defesa das unidades militares","descricao":"Fortalece exércitos em campanha.","modificadores":[{"atributo":"forca","operacao":"somar","valor":2,"escopo":"unidade","tags_alvo":["militar"]},{"atributo":"defesa","operacao":"somar","valor":1,"escopo":"unidade","tags_alvo":["militar"]}]},
    "Cultos comunitários": {"nome":"Cultos comunitários","tecnologia":"Cerimonial","icone":"fe","efeito":"+1 fé por cidade/turno","descricao":"Acumula fé para o futuro sistema religioso.","modificadores":[{"atributo":"fe_por_turno","operacao":"somar","valor":1,"escopo":"jogador"}]},
}

POLITICAS.update({
    'Planejamento urbano': {'nome':'Planejamento urbano','tecnologia':'Alvenaria','icone':'producao',
        'efeito':'+1 produção e +1 felicidade por cidade','descricao':'Coordena obras e serviços urbanos.',
        'modificadores':[{'atributo':'producao_por_turno','operacao':'somar','valor':1,'escopo':'jogador'},
                         {'atributo':'felicidade_por_turno','operacao':'somar','valor':1,'escopo':'jogador'}]},
    'Debate público': {'nome':'Debate público','tecnologia':'Filosofia','icone':'ciencia',
        'efeito':'+1 ciência e +1 cultura por cidade','descricao':'Estimula investigação e circulação de ideias.',
        'modificadores':[{'atributo':'ciencia_por_turno','operacao':'somar','valor':1,'escopo':'jogador'},
                         {'atributo':'cultura_por_turno','operacao':'somar','valor':1,'escopo':'jogador'}]},
    'Exército profissional': {'nome':'Exército profissional','tecnologia':'Táticas Militares','icone':'ouro',
        'efeito':'−1 manutenção de ouro das unidades militares','descricao':'Organiza o custeio permanente das forças.',
        'modificadores':[{'atributo':'manutencao_militar','operacao':'somar','valor':-1,'escopo':'jogador'}]},
})

GOVERNOS = {
    "Organização tribal": {"nome":"Organização tribal","vagas":1,"efeito":"Comunidades flexíveis e apenas uma política; não impõe uma direção econômica.","icone":"alimento","requisitos":[],"modificadores":[]},
    "Monarquia": {"nome":"Monarquia","vagas":2,"efeito":"Coroa e obras: +1 produção e +1 lealdade por cidade.","icone":"producao","requisitos":[{"tipo":"tecnologia","id":"Organização Cívica"},{"tipo":"tecnologia","id":"Cerimonial"}],"modificadores":[{"atributo":"producao_por_turno","valor":1,"escopo":"jogador","operacao":"somar"},{"atributo":"lealdade_por_turno","valor":1,"escopo":"jogador","operacao":"somar"}]},
    "Oligarquia": {"nome":"Oligarquia","vagas":2,"efeito":"Elite guerreira: +2 defesa, +1 força militar e −1 felicidade.","icone":"lealdade","requisitos":[{"tipo":"tecnologia","id":"Organização Cívica"},{"tipo":"tecnologia","id":"Arco e Flecha"}],"modificadores":[{"atributo":"defesa","valor":2,"escopo":"unidade","operacao":"somar","tags_alvo":["militar"]},{"atributo":"forca","valor":1,"escopo":"unidade","operacao":"somar","tags_alvo":["militar"]},{"atributo":"felicidade_por_turno","valor":-1,"escopo":"jogador","operacao":"somar"}]},
    "República": {"nome":"República","vagas":2,"efeito":"Cidadania comercial: +1 ouro e +1 cultura por cidade.","icone":"ouro","requisitos":[{"tipo":"tecnologia","id":"Organização Cívica"},{"tipo":"tecnologia","id":"Comércio"}],"modificadores":[{"atributo":"ouro_por_turno","valor":1,"escopo":"jogador","operacao":"somar"},{"atributo":"cultura_por_turno","valor":1,"escopo":"jogador","operacao":"somar"}]},
}

CRENCAS = {
    'Colheitas sagradas': {'recurso':'alimento','bonus':1,'efeito':'+1 alimento/cidade; fundação começa com maior pressão','pressao_inicial':10},
    'Ofícios devocionais': {'recurso':'producao','bonus':1,'efeito':'+1 produção/cidade; difusão ativa +8','difusao':8},
    'Tradição do conhecimento': {'recurso':'ciencia','bonus':1,'efeito':'+1 ciência/cidade; alcance ativo +2','alcance':2},
    'Oferendas comunitárias': {'recurso':'fe','bonus':1,'efeito':'+1 fé/cidade; difusão custa 5 fé a menos','custo_difusao':-5},
    'Hospitalidade': {'recurso':'ouro','bonus':1,'efeito':'+1 ouro/cidade; difusão ativa custa 3 fé a menos','custo_difusao':-3},
}

# Recursos que pertencem à civilização inteira, e não a uma cidade específica.
RECURSOS_GLOBAIS = ('ouro', 'ciencia', 'fe')
RECURSOS_LOCAIS_CIDADE = ('alimento', 'producao', 'lealdade', 'felicidade')

RECURSOS_ESTRATEGICOS = {
    'Cavalos': {'tecnologia':'Montaria','melhoria':'Pasto','bonus_cidade':'+2 alimento e +1 produção no tile'},
    'Ferro': {'tecnologia':'Metalurgia','melhoria':'Mina','bonus_cidade':'+2 produção no tile'},
    'Carvão': {'tecnologia':'Industrialização','melhoria':'Mina','bonus_cidade':'+3 produção no tile'},
    'Petróleo': {'tecnologia':'Combustão','melhoria':'Mina','bonus_cidade':'+2 produção e +2 ouro no tile'},
    'Urânio': {'tecnologia':'Energia Nuclear','melhoria':'Mina','bonus_cidade':'+2 produção e +2 ciência no tile'},
}

# Economia deliberadamente baixa no começo. Tecnologias e melhorias escalam depois.
RENDIMENTOS_BASE_CIDADE = {
    'alimento': 3,
    'producao': 2,
    'fe': 1,
    'ciencia': 1,
    'ouro': 1,
    'lealdade': 1,
    'felicidade': 0,
}

# O terreno sem melhoria contribui pouco. A cidade usa seu tile central e melhorias.
RENDIMENTOS_TERRENO = {
    'Grama': {'alimento': 1, 'producao': 0, 'ouro': 0, 'ciencia': 0, 'fe': 0},
    'Deserto': {'alimento': 0, 'producao': 0, 'ouro': 0, 'ciencia': 0, 'fe': 0},
    'Neve': {'alimento': 0, 'producao': 0, 'ouro': 0, 'ciencia': 0, 'fe': 0},
    'Montanha': {'alimento': 0, 'producao': 1, 'ouro': 0, 'ciencia': 0, 'fe': 0},
    'Água Rasa': {'alimento': 0, 'producao': 0, 'ouro': 1, 'ciencia': 0, 'fe': 0},
    'Água Profunda': {'alimento': 0, 'producao': 0, 'ouro': 0, 'ciencia': 0, 'fe': 0},
}

# Floresta é uma cobertura natural, não um terreno: preserva Grama/Neve e
# acrescenta produção sem exigir melhoria ou tecnologia.
RENDIMENTO_FLORESTA = {'producao': 1}

# Recursos especiais só dão seus bônus se o tile tiver uma melhoria compatível.
VARIANTES_TERRENO = {
    'Grama': [
        {'nome': None, 'peso': 68, 'icone': '', 'modificadores': {}, 'melhorias_ativadoras': []},
        {'nome': 'Solo Fértil', 'peso': 22, 'icone': '✿', 'modificadores': {'alimento': 1}, 'melhorias_ativadoras': ['Fazenda']},
        {'nome': 'Ferro', 'peso': 7, 'icone': '◆', 'modificadores': {'producao': 2}, 'melhorias_ativadoras': ['Mina'], 'recurso_estrategico':'Ferro','arte_procedural':True},
        {'nome': 'Cavalos', 'peso': 3, 'icone': '♞', 'modificadores': {'alimento': 2, 'producao': 1}, 'melhorias_ativadoras': ['Pasto'], 'recurso_estrategico':'Cavalos','arte_procedural':True},
    ],
    'Deserto': [
        {'nome': None, 'peso': 88, 'icone': '', 'modificadores': {}, 'melhorias_ativadoras': []},
        {'nome': 'Oásis', 'peso': 9, 'icone': '◉', 'modificadores': {'alimento': 1, 'ouro': 1}, 'melhorias_ativadoras': ['Fazenda']},
        {'nome': 'Petróleo', 'peso': 3, 'icone': '●', 'modificadores': {'producao': 2, 'ouro': 2}, 'melhorias_ativadoras': ['Mina'], 'recurso_estrategico':'Petróleo','arte_procedural':True},
    ],
    'Neve': [
        {'nome': None, 'peso': 94, 'icone': '', 'modificadores': {}, 'melhorias_ativadoras': []},
        {'nome': 'Ferro', 'peso': 3, 'icone': '◆', 'modificadores': {'producao': 2}, 'melhorias_ativadoras': ['Mina'], 'recurso_estrategico':'Ferro','arte_procedural':True},
        {'nome': 'Urânio', 'peso': 3, 'icone': '☢', 'modificadores': {'producao': 2, 'ciencia': 2}, 'melhorias_ativadoras': ['Mina'], 'recurso_estrategico':'Urânio','arte_procedural':True},
    ],
    'Montanha': [
        {'nome': None, 'peso': 70, 'icone': '', 'modificadores': {}, 'melhorias_ativadoras': []},
        {'nome': 'Ferro', 'peso': 18, 'icone': '◆', 'modificadores': {'producao': 2}, 'melhorias_ativadoras': ['Mina'], 'recurso_estrategico':'Ferro','arte_procedural':True},
        {'nome': 'Carvão', 'peso': 8, 'icone': '■', 'modificadores': {'producao': 3}, 'melhorias_ativadoras': ['Mina'], 'recurso_estrategico':'Carvão','arte_procedural':True},
        {'nome': 'Urânio', 'peso': 4, 'icone': '☢', 'modificadores': {'producao': 2, 'ciencia': 2}, 'melhorias_ativadoras': ['Mina'], 'recurso_estrategico':'Urânio','arte_procedural':True},
    ],
    'Água Rasa': [
        {'nome': None, 'peso': 70, 'icone': '', 'modificadores': {}, 'melhorias_ativadoras': []},
        {'nome': 'Peixes', 'peso': 30, 'icone': '♓', 'modificadores': {'alimento': 1}, 'melhorias_ativadoras': ['Barco de Pesca']},
    ],
    'Água Profunda': [
        {'nome': None, 'peso': 88, 'icone': '', 'modificadores': {}, 'melhorias_ativadoras': []},
        {'nome': 'Cardume', 'peso': 12, 'icone': '♓', 'modificadores': {'alimento': 1, 'ouro': 1}, 'melhorias_ativadoras': ['Barco de Pesca']},
    ],
}

# Melhorias terrestres atuais. Pesca fica preparada para tecnologia futura.
MELHORIAS = {
    'Fazenda': {'icone': '♨', 'bonus': {'alimento': 1}, 'terrenos': ["Grama","Deserto","Neve"], 'requisitos': [], 'tags': ['agricultura', 'alimento'], 'manutencao_ouro': 0, 'obsolescencia': {'substituido_por': None, 'tecnologia': None}},
    'Pasto': {'icone': '♧', 'bonus': {'alimento': 1}, 'terrenos': ["Grama","Deserto","Neve"], 'requisitos': [], 'tags': ['agricultura', 'alimento'], 'manutencao_ouro': 0, 'obsolescencia': {'substituido_por': None, 'tecnologia': None}},
    # Melhorias desbloqueadas por tecnologia.
    'Mina': {'icone': '⛏', 'bonus': {'producao': 1}, 'tecnologia': 'Metalurgia', 'terrenos': ["Grama","Deserto","Neve","Montanha"], 'requisitos': [], 'tags': ['producao', 'mineracao'], 'manutencao_ouro': 0, 'obsolescencia': {'substituido_por': None, 'tecnologia': None}},
    'Barco de Pesca': {'icone': '⚓', 'bonus': {'alimento': 1}, 'tecnologia': 'Navegação', 'custo_ouro': 5, 'terrenos': ["Água Rasa"], 'requisitos': [], 'tags': ['naval', 'alimento'], 'manutencao_ouro': 0, 'obsolescencia': {'substituido_por': None, 'tecnologia': None}},
}

# Efeitos de composição do entorno: pequenos, para não inflar a economia.
REGRAS_ENTORNO_CIDADE = [
    {
        'nome': 'Terras cultiváveis',
        'terrenos': ['Grama'], 'minimo': 5,
        'modificadores': [
            {'atributo': 'alimento_por_turno', 'operacao': 'somar', 'valor': 1},
        ],
    },
    {
        'nome': 'Relevo produtivo',
        'terrenos': ['Montanha'], 'minimo': 3,
        'modificadores': [
            {'atributo': 'producao_por_turno', 'operacao': 'somar', 'valor': 1},
            {'atributo': 'alimento_por_turno', 'operacao': 'subtrair', 'valor': 1},
        ],
    },
    {
        'nome': 'Acesso costeiro',
        'terrenos': ['Água Rasa', 'Água Profunda'], 'minimo': 3,
        'modificadores': [
            {'atributo': 'ouro_por_turno', 'operacao': 'somar', 'valor': 1},
        ],
    },
]

ICONES_RECURSOS = {
    'alimento': '●',
    'producao': '⚙',
    'ouro': '¤',
    'ciencia': '✦',
    'fe': '✝',
    'lealdade': '♥',
    'felicidade': '☺',
}

LIMITES_LEALDADE = [50, 100, 200, 300, 500]

ICONES_TERRENO = {
    'Grama': '♣',
    'Deserto': '☼',
    'Neve': '✧',
    'Montanha': '▲',
    'Água Rasa': '≈',
    'Água Profunda': '≋',
}


# Infraestrutura de mapa. Estradas podem coexistir com melhorias como Fazenda/Pasto.
INFRAESTRUTURA = {
    'Estrada': {
        'nome': 'Estrada',
        'icone': '═',
        'custo_movimento': 0.5,
        'bonus_conexao_capital': {'ouro': 1, 'lealdade': 1},
    },
    'Rio': {
        'nome': 'Rio',
        'bonus_cidade_ribeirinha': {'alimento': 1},
        'bonus_fazenda_ribeirinha': {'alimento': 1},
    },
}

# Geração procedural de rios. Números provisórios e fáceis de balancear.
CONFIG_RIOS = {
    # Meta de rios em um mapa-base 36x36; cresce proporcionalmente ao lado equivalente do mapa.
    # Valores mais altos deixam a hidrografia claramente presente sem explodir nos mapas grandes.
    'densidades': {
        'Poucos': 5.0,
        'Médio': 10.0,
        'Alto': 18.0,
    },
    'comprimento_minimo': 5,
    'tentativas_por_rio': 40,
    # Bacias diferentes mantêm uma faixa de separação visual/hidrológica.
    'distancia_min_bacias': {'Poucos': 2, 'Médio': 1, 'Alto': 1},
    'max_afluentes_por_rio': 2,
    'terrenos_nascente': ['Grama'],
    'terrenos_percurso': ['Grama', 'Deserto', 'Neve'],
}

# Conteúdo Medieval v0.41: continua as cadeias Antigas sem criar subsistemas paralelos.
UNIDADES.update({
    'Homem de Armas': {'nome':'Homem de Armas','sigla':'HA','letra':'H','marcador':'H*','icone':'H','movimento':1,'dominio':'terra',
        'custo_producao':42,'tecnologia':'Feudalismo','era':'Medieval','requisitos':[],'populacao_min':0,'consome_populacao':0,
        'melhorias_max':0,'capacidade_transporte':0,'forca':27,'defesa':23,'vida_max':100,'alcance':1,'classe':'corpo_a_corpo',
        'tags':['militar','terrestre','corpo_a_corpo','medieval'],'manutencao_ouro':2,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'arte_procedural':True},
    'Besteiro': {'nome':'Besteiro','sigla':'BE','letra':'B','marcador':'B>','icone':'B','movimento':1,'dominio':'terra',
        'custo_producao':40,'tecnologia':'Bestas','era':'Medieval','requisitos':[],'populacao_min':0,'consome_populacao':0,
        'melhorias_max':0,'capacidade_transporte':0,'forca':23,'defesa':11,'vida_max':100,'alcance':2,'classe':'distancia',
        'tags':['militar','terrestre','distancia','medieval'],'manutencao_ouro':2,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'arte_procedural':True},
    'Cavaleiro': {'nome':'Cavaleiro','sigla':'CA','letra':'C','marcador':'C+','icone':'C','movimento':2,'dominio':'terra',
        'custo_producao':48,'tecnologia':'Cavalaria Pesada','era':'Medieval','requisitos':[],'populacao_min':0,'consome_populacao':0,
        'melhorias_max':0,'capacidade_transporte':0,'forca':29,'defesa':21,'vida_max':100,'alcance':1,'classe':'cavalaria',
        'tags':['militar','terrestre','cavalaria','mobilidade','medieval'],'manutencao_ouro':2,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'arte_procedural':True},
    'Trabuco': {'nome':'Trabuco','sigla':'TB','letra':'T','marcador':'T#','icone':'T','movimento':1,'dominio':'terra',
        'custo_producao':50,'tecnologia':'Fortificações','era':'Medieval','requisitos':[],'populacao_min':0,'consome_populacao':0,
        'melhorias_max':0,'capacidade_transporte':0,'forca':26,'defesa':8,'vida_max':100,'alcance':2,'classe':'cerco',
        'tags':['militar','terrestre','distancia','cerco','medieval'],'manutencao_ouro':2,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'arte_procedural':True},
    'Coca': {'nome':'Coca','sigla':'CO','letra':'C','marcador':'C~','icone':'C','movimento':4,'dominio':'mar_raso',
        'custo_producao':46,'tecnologia':'Navegação Medieval','era':'Medieval','requisitos':[{'tipo':'costeira'}],
        'populacao_min':0,'consome_populacao':0,'melhorias_max':0,'capacidade_transporte':2,'forca':21,'defesa':18,
        'vida_max':100,'alcance':1,'classe':'naval','tags':['militar','naval','transporte','trabalho_naval','medieval'],
        'manutencao_ouro':2,'obsolescencia':{'substituido_por':None,'tecnologia':None},
        'transporta_dominios':['terra'],'arte_procedural':True},
})

CONSTRUCOES.update({
    'Castelo': {'nome':'Castelo','sigla':'CS','custo_producao':54,'tecnologia':'Fortificações','era':'Medieval',
        'requisitos':[{'tipo':'construcao','id':'Muralha'}],'tags':['cidade','medieval','defesa'],'manutencao_ouro':2,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'modificadores':[],
        'resistencia_bonus':40,'defesa_urbana':5,'arte_procedural':True},
    'Universidade': {'nome':'Universidade','sigla':'UN','custo_producao':56,'tecnologia':'Escolástica','era':'Medieval',
        'requisitos':[{'tipo':'construcao','id':'Academia'}],'tags':['cidade','medieval','ciencia','cultura'],'manutencao_ouro':2,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'modificadores':[
            {'atributo':'ciencia_por_turno','operacao':'somar','valor':4,'escopo':'cidade'}],'arte_procedural':True},
    'Catedral': {'nome':'Catedral','sigla':'CT','custo_producao':52,'tecnologia':'Teologia','era':'Medieval',
        'requisitos':[{'tipo':'construcao','id':'Templo'}],'tags':['cidade','medieval','religiao','felicidade','cultura'],'manutencao_ouro':2,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'modificadores':[
            {'atributo':'fe_por_turno','operacao':'somar','valor':3,'escopo':'cidade'},
            {'atributo':'felicidade_por_turno','operacao':'somar','valor':2,'escopo':'cidade'}],'arte_procedural':True},
    'Salão das Guildas': {'nome':'Salão das Guildas','sigla':'SG','custo_producao':50,'tecnologia':'Guildas','era':'Medieval',
        'requisitos':[{'tipo':'construcao','id':'Oficina'}],'tags':['cidade','medieval','producao','ouro'],'manutencao_ouro':2,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'modificadores':[
            {'atributo':'producao_por_turno','operacao':'somar','valor':2,'escopo':'cidade'},
            {'atributo':'ouro_por_turno','operacao':'somar','valor':2,'escopo':'cidade'}],'arte_procedural':True},
    'Porto': {'nome':'Porto','sigla':'PO','custo_producao':48,'tecnologia':'Navegação Medieval','era':'Medieval',
        'requisitos':[{'tipo':'costeira'},{'tipo':'construcao','id':'Mercado'}],'tags':['cidade','medieval','ouro','naval'],'manutencao_ouro':2,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'modificadores':[
            {'atributo':'ouro_por_turno','operacao':'somar','valor':3,'escopo':'cidade'}],'arte_procedural':True},
})

TECNOLOGIAS.update({
    'Feudalismo': {'nome':'Feudalismo','era':'Medieval','pre_requisitos':['Organização Cívica','Montaria'],
        'custo_ciencia':30,'desbloqueia_unidades':['Homem de Armas'],'tags':['sociedade','militar'],'arte_procedural':True},
    'Teologia': {'nome':'Teologia','era':'Medieval','pre_requisitos':['Filosofia','Cerimonial'],
        'custo_ciencia':30,'desbloqueia_construcoes':['Catedral'],'tags':['religiao','cultura'],'arte_procedural':True},
    'Escolástica': {'nome':'Escolástica','era':'Medieval','pre_requisitos':['Filosofia','Engenharia'],
        'custo_ciencia':32,'desbloqueia_construcoes':['Universidade'],'tags':['ciencia','cultura'],'arte_procedural':True},
    'Guildas': {'nome':'Guildas','era':'Medieval','pre_requisitos':['Moeda','Engenharia'],
        'custo_ciencia':32,'desbloqueia_construcoes':['Salão das Guildas'],'tags':['economia','producao'],'arte_procedural':True},
    'Bestas': {'nome':'Bestas','era':'Medieval','pre_requisitos':['Táticas Militares','Engenharia'],
        'custo_ciencia':30,'desbloqueia_unidades':['Besteiro'],'tags':['militar'],'arte_procedural':True},
    'Fortificações': {'nome':'Fortificações','era':'Medieval','pre_requisitos':['Engenharia','Táticas Militares'],
        'custo_ciencia':34,'desbloqueia_unidades':['Trabuco'],'desbloqueia_construcoes':['Castelo'],
        'tags':['militar','defesa','cerco'],'arte_procedural':True},
    'Cavalaria Pesada': {'nome':'Cavalaria Pesada','era':'Medieval','pre_requisitos':['Feudalismo','Fortificações'],
        'custo_ciencia':36,'desbloqueia_unidades':['Cavaleiro'],'tags':['militar','mobilidade'],'arte_procedural':True},
    'Navegação Medieval': {'nome':'Navegação Medieval','era':'Medieval','pre_requisitos':['Construção Naval','Moeda'],
        'custo_ciencia':34,'desbloqueia_unidades':['Coca'],'desbloqueia_construcoes':['Porto'],
        'tags':['naval','economia'],'arte_procedural':True},
    'Administração Real': {'nome':'Administração Real','era':'Medieval','pre_requisitos':['Feudalismo','Guildas','Teologia'],
        'custo_ciencia':40,'tags':['governo','sociedade'],'modificadores':[
            {'atributo':'lealdade_por_turno','operacao':'somar','valor':1,'escopo':'jogador'}],'arte_procedural':True},
})

POLITICAS.update({
    'Vassalagem': {'nome':'Vassalagem','tecnologia':'Feudalismo','icone':'producao',
        'efeito':'+2 produção por cidade','descricao':'Mobiliza obrigações produtivas da ordem feudal.',
        'modificadores':[{'atributo':'producao_por_turno','operacao':'somar','valor':2,'escopo':'jogador'}]},
    'Escolástica monástica': {'nome':'Escolástica monástica','tecnologia':'Escolástica','icone':'ciencia',
        'efeito':'+2 ciência e +1 fé por cidade','descricao':'Integra estudo, escrita e vida religiosa.',
        'modificadores':[{'atributo':'ciencia_por_turno','operacao':'somar','valor':2,'escopo':'jogador'},
                         {'atributo':'fe_por_turno','operacao':'somar','valor':1,'escopo':'jogador'}]},
    'Privilégios das guildas': {'nome':'Privilégios das guildas','tecnologia':'Guildas','icone':'ouro',
        'efeito':'+2 ouro por cidade','descricao':'Protege corporações e mercados urbanos.',
        'modificadores':[{'atributo':'ouro_por_turno','operacao':'somar','valor':2,'escopo':'jogador'}]},
    'Código de cavalaria': {'nome':'Código de cavalaria','tecnologia':'Cavalaria Pesada','icone':'lealdade',
        'efeito':'+2 força e +2 defesa da cavalaria','descricao':'Disciplina a elite montada.',
        'modificadores':[{'atributo':'forca','operacao':'somar','valor':2,'escopo':'unidade','tags_alvo':['cavalaria']},
                         {'atributo':'defesa','operacao':'somar','valor':2,'escopo':'unidade','tags_alvo':['cavalaria']}]},
})

GOVERNOS.update({
    'Monarquia feudal': {'nome':'Monarquia feudal','vagas':3,'efeito':'+2 produção e +1 lealdade por cidade','icone':'producao',
        'requisitos':[{'tipo':'tecnologia','id':'Administração Real'},{'tipo':'tecnologia','id':'Feudalismo'}],
        'modificadores':[{'atributo':'producao_por_turno','valor':2,'escopo':'jogador','operacao':'somar'},
                         {'atributo':'lealdade_por_turno','valor':1,'escopo':'jogador','operacao':'somar'}]},
    'Teocracia': {'nome':'Teocracia','vagas':3,'efeito':'+2 fé e +1 felicidade por cidade','icone':'fe',
        'requisitos':[{'tipo':'tecnologia','id':'Administração Real'},{'tipo':'tecnologia','id':'Teologia'}],
        'modificadores':[{'atributo':'fe_por_turno','valor':2,'escopo':'jogador','operacao':'somar'},
                         {'atributo':'felicidade_por_turno','valor':1,'escopo':'jogador','operacao':'somar'}]},
    'República mercantil': {'nome':'República mercantil','vagas':3,'efeito':'+2 ouro e +1 ciência por cidade','icone':'ouro',
        'requisitos':[{'tipo':'tecnologia','id':'Administração Real'},{'tipo':'tecnologia','id':'Guildas'}],
        'modificadores':[{'atributo':'ouro_por_turno','valor':2,'escopo':'jogador','operacao':'somar'},
                         {'atributo':'ciencia_por_turno','valor':1,'escopo':'jogador','operacao':'somar'}]},
})

# Cadeias de obsolescência e modernização medievais.
for _origem,_destino,_tecnologia,_custo in (
    ('Espadachim','Homem de Armas','Feudalismo',30),('Arqueiro','Besteiro','Bestas',28),
    ('Cavalaria','Cavaleiro','Cavalaria Pesada',35),('Catapulta','Trabuco','Fortificações',32),
    ('Trirreme','Coca','Navegação Medieval',30)):
    UNIDADES[_origem]['modernizacao']={'destino':_destino,'tecnologia':_tecnologia,'custo_ouro':_custo}
    UNIDADES[_origem]['obsolescencia']={'substituido_por':_destino,'tecnologia':_tecnologia}

# Conteúdo Contemporâneo v0.44: mecanização, computação, energia e redes globais.
UNIDADES.update({
    'Infantaria Mecanizada': {'nome':'Infantaria Mecanizada','sigla':'IM','letra':'I','marcador':'I!','icone':'I',
        'movimento':2,'dominio':'terra','custo_producao':148,'tecnologia':'Guerra Moderna','era':'Contemporânea',
        'requisitos':[],'populacao_min':0,'consome_populacao':0,'melhorias_max':0,'capacidade_transporte':0,
        'forca':66,'defesa':58,'vida_max':100,'alcance':1,'classe':'corpo_a_corpo',
        'tags':['militar','terrestre','corpo_a_corpo','mecanizada','contemporanea'],'manutencao_ouro':5,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'arte_procedural':True},
    'Forças Especiais': {'nome':'Forças Especiais','sigla':'FE','letra':'F','marcador':'F>','icone':'F',
        'movimento':2,'dominio':'terra','custo_producao':144,'tecnologia':'Operações Especiais','era':'Contemporânea',
        'requisitos':[],'populacao_min':0,'consome_populacao':0,'melhorias_max':0,'capacidade_transporte':0,
        'forca':62,'defesa':44,'vida_max':100,'alcance':2,'classe':'distancia',
        'tags':['militar','terrestre','distancia','mobilidade','contemporanea'],'manutencao_ouro':5,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'arte_procedural':True},
    'Tanque': {'nome':'Tanque','sigla':'TQ','letra':'T','marcador':'T!','icone':'T','movimento':3,'dominio':'terra',
        'custo_producao':156,'tecnologia':'Combustão','era':'Contemporânea','requisitos':[],'populacao_min':0,
        'consome_populacao':0,'melhorias_max':0,'capacidade_transporte':0,'forca':70,'defesa':60,'vida_max':100,
        'alcance':1,'classe':'blindado','tags':['militar','terrestre','cavalaria','mobilidade','blindado','contemporanea'],
        'manutencao_ouro':5,'obsolescencia':{'substituido_por':None,'tecnologia':None},'arte_procedural':True},
    'Artilharia de Foguetes': {'nome':'Artilharia de Foguetes','sigla':'AF','letra':'A','marcador':'A=','icone':'A',
        'movimento':2,'dominio':'terra','custo_producao':160,'tecnologia':'Foguetes','era':'Contemporânea',
        'requisitos':[],'populacao_min':0,'consome_populacao':0,'melhorias_max':0,'capacidade_transporte':0,
        'forca':68,'defesa':25,'vida_max':100,'alcance':4,'classe':'cerco',
        'tags':['militar','terrestre','distancia','cerco','contemporanea'],'manutencao_ouro':5,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'arte_procedural':True},
    'Cruzador': {'nome':'Cruzador','sigla':'CZ','letra':'C','marcador':'C≈','icone':'C','movimento':6,'dominio':'mar',
        'custo_producao':164,'tecnologia':'Globalização','era':'Contemporânea','requisitos':[{'tipo':'costeira'}],
        'populacao_min':0,'consome_populacao':0,'melhorias_max':0,'capacidade_transporte':2,'forca':62,'defesa':56,
        'vida_max':100,'alcance':3,'classe':'naval','tags':['militar','naval','transporte','trabalho_naval','oceanico','contemporanea'],
        'manutencao_ouro':5,'obsolescencia':{'substituido_por':None,'tecnologia':None},
        'transporta_dominios':['terra'],'arte_procedural':True},
})

CONSTRUCOES.update({
    'Aeroporto': {'nome':'Aeroporto','sigla':'AE','custo_producao':142,'tecnologia':'Aviação','era':'Contemporânea',
        'requisitos':[{'tipo':'construcao','id':'Fábrica'}],'tags':['cidade','contemporanea','producao','ouro'],'manutencao_ouro':5,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'modificadores':[
            {'atributo':'producao_por_turno','operacao':'somar','valor':3,'escopo':'cidade'},
            {'atributo':'ouro_por_turno','operacao':'somar','valor':4,'escopo':'cidade'}],'arte_procedural':True},
    'Centro de Mídia': {'nome':'Centro de Mídia','sigla':'CM','custo_producao':136,'tecnologia':'Comunicações de Massa','era':'Contemporânea',
        'requisitos':[{'tipo':'construcao','id':'Tipografia'}],'tags':['cidade','contemporanea','cultura','felicidade'],'manutencao_ouro':5,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'modificadores':[
            {'atributo':'felicidade_por_turno','operacao':'somar','valor':2,'escopo':'cidade'}],'arte_procedural':True},
    'Centro de Pesquisa': {'nome':'Centro de Pesquisa','sigla':'CP','custo_producao':146,'tecnologia':'Computação','era':'Contemporânea',
        'requisitos':[{'tipo':'construcao','id':'Observatório'}],'tags':['cidade','contemporanea','ciencia'],'manutencao_ouro':5,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'modificadores':[
            {'atributo':'ciencia_por_turno','operacao':'somar','valor':9,'escopo':'cidade'}],'arte_procedural':True},
    'Hospital Moderno': {'nome':'Hospital Moderno','sigla':'HM','custo_producao':140,'tecnologia':'Medicina Avançada','era':'Contemporânea',
        'requisitos':[{'tipo':'construcao','id':'Hospital'}],'tags':['cidade','contemporanea','alimento','felicidade'],'manutencao_ouro':5,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'modificadores':[
            {'atributo':'alimento_por_turno','operacao':'somar','valor':5,'escopo':'cidade'},
            {'atributo':'felicidade_por_turno','operacao':'somar','valor':4,'escopo':'cidade'}],'arte_procedural':True},
    'Usina Nuclear': {'nome':'Usina Nuclear','sigla':'UN','custo_producao':168,'tecnologia':'Energia Nuclear','era':'Contemporânea',
        'requisitos':[{'tipo':'construcao','id':'Usina Elétrica'}],'tags':['cidade','contemporanea','producao','ciencia'],'manutencao_ouro':6,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'modificadores':[
            {'atributo':'producao_por_turno','operacao':'somar','valor':8,'escopo':'cidade'},
            {'atributo':'ciencia_por_turno','operacao':'somar','valor':3,'escopo':'cidade'}],'arte_procedural':True},
    'Centro Financeiro': {'nome':'Centro Financeiro','sigla':'CF','custo_producao':150,'tecnologia':'Globalização','era':'Contemporânea',
        'requisitos':[{'tipo':'construcao','id':'Bolsa de Valores'}],'tags':['cidade','contemporanea','ouro'],'manutencao_ouro':5,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'modificadores':[
            {'atributo':'ouro_por_turno','operacao':'somar','valor':10,'escopo':'cidade'}],'arte_procedural':True},
})

TECNOLOGIAS.update({
    'Combustão': {'nome':'Combustão','era':'Contemporânea','pre_requisitos':['Industrialização','Ferrovias'],
        'custo_ciencia':112,'desbloqueia_unidades':['Tanque'],'tags':['producao','militar','mobilidade'],'arte_procedural':True},
    'Aviação': {'nome':'Aviação','era':'Contemporânea','pre_requisitos':['Combustão','Eletricidade'],
        'custo_ciencia':116,'desbloqueia_construcoes':['Aeroporto'],'tags':['mobilidade','producao','ouro'],'arte_procedural':True},
    'Comunicações de Massa': {'nome':'Comunicações de Massa','era':'Contemporânea','pre_requisitos':['Eletricidade','Iluminismo'],
        'custo_ciencia':108,'desbloqueia_construcoes':['Centro de Mídia'],'tags':['cultura','sociedade'],'arte_procedural':True},
    'Computação': {'nome':'Computação','era':'Contemporânea','pre_requisitos':['Eletricidade','Produção em Massa'],
        'custo_ciencia':122,'desbloqueia_construcoes':['Centro de Pesquisa'],'tags':['ciencia','producao'],'arte_procedural':True},
    'Medicina Avançada': {'nome':'Medicina Avançada','era':'Contemporânea','pre_requisitos':['Medicina Moderna','Eletricidade'],
        'custo_ciencia':112,'desbloqueia_construcoes':['Hospital Moderno'],'tags':['alimento','sociedade','ciencia'],'arte_procedural':True},
    'Energia Nuclear': {'nome':'Energia Nuclear','era':'Contemporânea','pre_requisitos':['Computação','Artilharia Industrial'],
        'custo_ciencia':130,'desbloqueia_construcoes':['Usina Nuclear'],'tags':['producao','ciencia'],'arte_procedural':True},
    'Guerra Moderna': {'nome':'Guerra Moderna','era':'Contemporânea','pre_requisitos':['Nacionalismo','Combustão'],
        'custo_ciencia':118,'desbloqueia_unidades':['Infantaria Mecanizada'],'tags':['militar','mobilidade'],'arte_procedural':True},
    'Operações Especiais': {'nome':'Operações Especiais','era':'Contemporânea',
        'pre_requisitos':['Guerra Moderna','Comunicações de Massa'],'custo_ciencia':124,
        'desbloqueia_unidades':['Forças Especiais'],'tags':['militar','mobilidade'],'arte_procedural':True},
    'Foguetes': {'nome':'Foguetes','era':'Contemporânea','pre_requisitos':['Artilharia Industrial','Computação'],
        'custo_ciencia':128,'desbloqueia_unidades':['Artilharia de Foguetes'],'tags':['militar','cerco','ciencia'],'arte_procedural':True},
    'Globalização': {'nome':'Globalização','era':'Contemporânea',
        'pre_requisitos':['Computação','Comunicações de Massa','Blindagem Naval'],'custo_ciencia':126,
        'desbloqueia_unidades':['Cruzador'],'desbloqueia_construcoes':['Centro Financeiro'],
        'tags':['economia','naval','sociedade'],'arte_procedural':True},
})

POLITICAS.update({
    'Estado de bem-estar': {'nome':'Estado de bem-estar','tecnologia':'Medicina Avançada','icone':'felicidade',
        'efeito':'+3 felicidade e +2 alimento por cidade','descricao':'Universaliza serviços e proteção social.',
        'modificadores':[{'atributo':'felicidade_por_turno','operacao':'somar','valor':3,'escopo':'jogador'},
                         {'atributo':'alimento_por_turno','operacao':'somar','valor':2,'escopo':'jogador'}]},
    'Economia global': {'nome':'Economia global','tecnologia':'Globalização','icone':'ouro','efeito':'+6 ouro por cidade',
        'descricao':'Integra mercados e cadeias de produção mundiais.','modificadores':[
            {'atributo':'ouro_por_turno','operacao':'somar','valor':6,'escopo':'jogador'}]},
    'Revolução digital': {'nome':'Revolução digital','tecnologia':'Computação','icone':'ciencia','efeito':'+5 ciência por cidade',
        'descricao':'Difunde cálculo eletrônico e redes de informação.','modificadores':[
            {'atributo':'ciencia_por_turno','operacao':'somar','valor':5,'escopo':'jogador'}]},
    'Complexo industrial-militar': {'nome':'Complexo industrial-militar','tecnologia':'Guerra Moderna','icone':'producao',
        'efeito':'+5 produção por cidade e −2 manutenção militar','descricao':'Integra indústria, pesquisa e defesa.',
        'modificadores':[{'atributo':'producao_por_turno','operacao':'somar','valor':5,'escopo':'jogador'},
                         {'atributo':'manutencao_militar','operacao':'somar','valor':-2,'escopo':'jogador'}]},
    'Defesa integrada': {'nome':'Defesa integrada','tecnologia':'Operações Especiais','icone':'lealdade',
        'efeito':'+4 força e defesa militar','descricao':'Coordena inteligência, comunicações e forças combinadas.',
        'modificadores':[{'atributo':'forca','operacao':'somar','valor':4,'escopo':'unidade','tags_alvo':['militar']},
                         {'atributo':'defesa','operacao':'somar','valor':4,'escopo':'unidade','tags_alvo':['militar']}]},
})

GOVERNOS.update({
    'Democracia liberal': {'nome':'Democracia liberal','vagas':6,
        'efeito':'+3 ciência, +3 cultura e +2 felicidade por cidade','icone':'ciencia',
        'requisitos':[{'tipo':'tecnologia','id':'Comunicações de Massa'},{'tipo':'tecnologia','id':'Globalização'}],
        'modificadores':[{'atributo':'ciencia_por_turno','valor':3,'escopo':'jogador','operacao':'somar'},
                         {'atributo':'cultura_por_turno','valor':3,'escopo':'jogador','operacao':'somar'},
                         {'atributo':'felicidade_por_turno','valor':2,'escopo':'jogador','operacao':'somar'}]},
    'Estado social': {'nome':'Estado social','vagas':6,'efeito':'+3 alimento, +3 felicidade e +2 lealdade por cidade','icone':'felicidade',
        'requisitos':[{'tipo':'tecnologia','id':'Medicina Avançada'},{'tipo':'tecnologia','id':'Comunicações de Massa'}],
        'modificadores':[{'atributo':'alimento_por_turno','valor':3,'escopo':'jogador','operacao':'somar'},
                         {'atributo':'felicidade_por_turno','valor':3,'escopo':'jogador','operacao':'somar'},
                         {'atributo':'lealdade_por_turno','valor':2,'escopo':'jogador','operacao':'somar'}]},
    'Tecnocracia': {'nome':'Tecnocracia','vagas':6,'efeito':'+5 ciência e +3 produção por cidade','icone':'producao',
        'requisitos':[{'tipo':'tecnologia','id':'Computação'},{'tipo':'tecnologia','id':'Energia Nuclear'}],
        'modificadores':[{'atributo':'ciencia_por_turno','valor':5,'escopo':'jogador','operacao':'somar'},
                         {'atributo':'producao_por_turno','valor':3,'escopo':'jogador','operacao':'somar'}]},
})

# Conteúdo Industrial v0.43: vapor, eletricidade, ferrovias e produção em massa.
UNIDADES.update({
    'Fuzileiro': {'nome':'Fuzileiro','sigla':'FZ','letra':'F','marcador':'F!','icone':'F','movimento':1,'dominio':'terra',
        'custo_producao':98,'tecnologia':'Nacionalismo','era':'Industrial','requisitos':[],'populacao_min':0,
        'consome_populacao':0,'melhorias_max':0,'capacidade_transporte':0,'forca':48,'defesa':40,'vida_max':100,
        'alcance':1,'classe':'corpo_a_corpo','tags':['militar','terrestre','corpo_a_corpo','industrial'],
        'manutencao_ouro':4,'obsolescencia':{'substituido_por':None,'tecnologia':None},'arte_procedural':True},
    'Metralhadora': {'nome':'Metralhadora','sigla':'MT','letra':'M','marcador':'M>','icone':'M','movimento':1,'dominio':'terra',
        'custo_producao':96,'tecnologia':'Produção em Massa','era':'Industrial','requisitos':[],'populacao_min':0,
        'consome_populacao':0,'melhorias_max':0,'capacidade_transporte':0,'forca':45,'defesa':30,'vida_max':100,
        'alcance':2,'classe':'distancia','tags':['militar','terrestre','distancia','industrial'],'manutencao_ouro':4,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'arte_procedural':True},
    'Cavalaria Moderna': {'nome':'Cavalaria Moderna','sigla':'CM','letra':'C','marcador':'C!','icone':'C','movimento':3,'dominio':'terra',
        'custo_producao':104,'tecnologia':'Nacionalismo','era':'Industrial','requisitos':[],'populacao_min':0,
        'consome_populacao':0,'melhorias_max':0,'capacidade_transporte':0,'forca':51,'defesa':38,'vida_max':100,
        'alcance':1,'classe':'cavalaria','tags':['militar','terrestre','cavalaria','mobilidade','industrial'],
        'manutencao_ouro':4,'obsolescencia':{'substituido_por':None,'tecnologia':None},'arte_procedural':True},
    'Artilharia': {'nome':'Artilharia','sigla':'AR','letra':'A','marcador':'A=','icone':'A','movimento':1,'dominio':'terra',
        'custo_producao':108,'tecnologia':'Artilharia Industrial','era':'Industrial','requisitos':[],'populacao_min':0,
        'consome_populacao':0,'melhorias_max':0,'capacidade_transporte':0,'forca':50,'defesa':18,'vida_max':100,
        'alcance':3,'classe':'cerco','tags':['militar','terrestre','distancia','cerco','industrial'],
        'manutencao_ouro':4,'obsolescencia':{'substituido_por':None,'tecnologia':None},'arte_procedural':True},
    'Encouraçado': {'nome':'Encouraçado','sigla':'EN','letra':'E','marcador':'E≈','icone':'E','movimento':5,'dominio':'mar',
        'custo_producao':112,'tecnologia':'Blindagem Naval','era':'Industrial','requisitos':[{'tipo':'costeira'}],
        'populacao_min':0,'consome_populacao':0,'melhorias_max':0,'capacidade_transporte':2,'forca':44,'defesa':40,
        'vida_max':100,'alcance':2,'classe':'naval','tags':['militar','naval','transporte','trabalho_naval','oceanico','industrial'],
        'manutencao_ouro':4,'obsolescencia':{'substituido_por':None,'tecnologia':None},
        'transporta_dominios':['terra'],'arte_procedural':True},
})

CONSTRUCOES.update({
    'Ópera': {'nome':'Ópera','sigla':'OP','custo_producao':92,'tecnologia':'Iluminismo','era':'Industrial',
        'requisitos':[{'tipo':'construcao','id':'Teatro'}],'tags':['cidade','industrial','cultura','felicidade'],'manutencao_ouro':4,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'modificadores':[
            {'atributo':'felicidade_por_turno','operacao':'somar','valor':2,'escopo':'cidade'}],'arte_procedural':True},
    'Fábrica': {'nome':'Fábrica','sigla':'FA','custo_producao':104,'tecnologia':'Máquina a Vapor','era':'Industrial',
        'requisitos':[{'tipo':'construcao','id':'Oficina'}],'tags':['cidade','industrial','producao'],'manutencao_ouro':4,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'modificadores':[
            {'atributo':'producao_por_turno','operacao':'somar','valor':5,'escopo':'cidade'}],'arte_procedural':True},
    'Bolsa de Valores': {'nome':'Bolsa de Valores','sigla':'BV','custo_producao':102,'tecnologia':'Industrialização','era':'Industrial',
        'requisitos':[{'tipo':'construcao','id':'Banco'}],'tags':['cidade','industrial','ouro'],'manutencao_ouro':4,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'modificadores':[
            {'atributo':'ouro_por_turno','operacao':'somar','valor':7,'escopo':'cidade'}],'arte_procedural':True},
    'Usina Elétrica': {'nome':'Usina Elétrica','sigla':'UE','custo_producao':112,'tecnologia':'Eletricidade','era':'Industrial',
        'requisitos':[{'tipo':'construcao','id':'Fábrica'}],'tags':['cidade','industrial','producao','ciencia'],'manutencao_ouro':5,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'modificadores':[
            {'atributo':'producao_por_turno','operacao':'somar','valor':4,'escopo':'cidade'},
            {'atributo':'ciencia_por_turno','operacao':'somar','valor':2,'escopo':'cidade'}],'arte_procedural':True},
    'Hospital': {'nome':'Hospital','sigla':'HO','custo_producao':100,'tecnologia':'Medicina Moderna','era':'Industrial',
        'requisitos':[{'tipo':'construcao','id':'Aqueduto'}],'tags':['cidade','industrial','alimento','felicidade'],'manutencao_ouro':4,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'modificadores':[
            {'atributo':'alimento_por_turno','operacao':'somar','valor':3,'escopo':'cidade'},
            {'atributo':'felicidade_por_turno','operacao':'somar','valor':3,'escopo':'cidade'}],'arte_procedural':True},
    'Estaleiro': {'nome':'Estaleiro','sigla':'ES','custo_producao':108,'tecnologia':'Blindagem Naval','era':'Industrial',
        'requisitos':[{'tipo':'costeira'},{'tipo':'construcao','id':'Doca'}],'tags':['cidade','industrial','producao','ouro','naval'],'manutencao_ouro':4,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'modificadores':[
            {'atributo':'producao_por_turno','operacao':'somar','valor':4,'escopo':'cidade'},
            {'atributo':'ouro_por_turno','operacao':'somar','valor':2,'escopo':'cidade'}],'arte_procedural':True},
})

TECNOLOGIAS.update({
    'Iluminismo': {'nome':'Iluminismo','era':'Industrial','pre_requisitos':['Humanismo','Imprensa'],
        'custo_ciencia':70,'desbloqueia_construcoes':['Ópera'],'tags':['cultura','sociedade','ciencia'],'arte_procedural':True},
    'Máquina a Vapor': {'nome':'Máquina a Vapor','era':'Industrial','pre_requisitos':['Balística','Engenharia Naval'],
        'custo_ciencia':72,'desbloqueia_construcoes':['Fábrica'],'tags':['producao','engenharia'],'arte_procedural':True},
    'Industrialização': {'nome':'Industrialização','era':'Industrial','pre_requisitos':['Máquina a Vapor','Bancos'],
        'custo_ciencia':78,'desbloqueia_construcoes':['Bolsa de Valores'],'tags':['producao','economia'],'arte_procedural':True},
    'Ferrovias': {'nome':'Ferrovias','era':'Industrial','pre_requisitos':['Máquina a Vapor','Estado Centralizado'],
        'custo_ciencia':74,'tags':['producao','economia'],'modificadores':[
            {'atributo':'producao_por_turno','operacao':'somar','valor':1,'escopo':'jogador'},
            {'atributo':'ouro_por_turno','operacao':'somar','valor':1,'escopo':'jogador'}],'arte_procedural':True},
    'Eletricidade': {'nome':'Eletricidade','era':'Industrial','pre_requisitos':['Industrialização','Astronomia'],
        'custo_ciencia':80,'desbloqueia_construcoes':['Usina Elétrica'],'tags':['producao','ciencia'],'arte_procedural':True},
    'Medicina Moderna': {'nome':'Medicina Moderna','era':'Industrial','pre_requisitos':['Iluminismo','Astronomia'],
        'custo_ciencia':72,'desbloqueia_construcoes':['Hospital'],'tags':['alimento','sociedade','ciencia'],'arte_procedural':True},
    'Nacionalismo': {'nome':'Nacionalismo','era':'Industrial','pre_requisitos':['Iluminismo','Estado Centralizado'],
        'custo_ciencia':76,'desbloqueia_unidades':['Fuzileiro','Cavalaria Moderna'],'tags':['militar','sociedade'],'arte_procedural':True},
    'Artilharia Industrial': {'nome':'Artilharia Industrial','era':'Industrial','pre_requisitos':['Industrialização','Balística'],
        'custo_ciencia':78,'desbloqueia_unidades':['Artilharia'],'tags':['militar','cerco','producao'],'arte_procedural':True},
    'Produção em Massa': {'nome':'Produção em Massa','era':'Industrial','pre_requisitos':['Eletricidade','Ferrovias','Nacionalismo'],
        'custo_ciencia':84,'desbloqueia_unidades':['Metralhadora'],'tags':['militar','producao'],'arte_procedural':True},
    'Blindagem Naval': {'nome':'Blindagem Naval','era':'Industrial','pre_requisitos':['Máquina a Vapor','Engenharia Naval'],
        'custo_ciencia':80,'desbloqueia_unidades':['Encouraçado'],'desbloqueia_construcoes':['Estaleiro'],
        'tags':['militar','naval','producao'],'arte_procedural':True},
})

POLITICAS.update({
    'Liberdade de imprensa': {'nome':'Liberdade de imprensa','tecnologia':'Iluminismo','icone':'ciencia',
        'efeito':'+2 ciência e +2 cultura por cidade','descricao':'Amplia circulação pública de ideias e informação.',
        'modificadores':[{'atributo':'ciencia_por_turno','operacao':'somar','valor':2,'escopo':'jogador'},
                         {'atributo':'cultura_por_turno','operacao':'somar','valor':2,'escopo':'jogador'}]},
    'Liberalismo econômico': {'nome':'Liberalismo econômico','tecnologia':'Industrialização','icone':'ouro',
        'efeito':'+4 ouro por cidade','descricao':'Estimula investimento e circulação de capital.',
        'modificadores':[{'atributo':'ouro_por_turno','operacao':'somar','valor':4,'escopo':'jogador'}]},
    'Sindicalismo': {'nome':'Sindicalismo','tecnologia':'Produção em Massa','icone':'felicidade',
        'efeito':'+2 felicidade e +2 produção por cidade','descricao':'Organiza o trabalho urbano e suas reivindicações.',
        'modificadores':[{'atributo':'felicidade_por_turno','operacao':'somar','valor':2,'escopo':'jogador'},
                         {'atributo':'producao_por_turno','operacao':'somar','valor':2,'escopo':'jogador'}]},
    'Mobilização nacional': {'nome':'Mobilização nacional','tecnologia':'Nacionalismo','icone':'producao',
        'efeito':'+4 produção por cidade e −1 manutenção militar','descricao':'Coordena recursos civis e militares do Estado.',
        'modificadores':[{'atributo':'producao_por_turno','operacao':'somar','valor':4,'escopo':'jogador'},
                         {'atributo':'manutencao_militar','operacao':'somar','valor':-1,'escopo':'jogador'}]},
    'Supremacia naval': {'nome':'Supremacia naval','tecnologia':'Blindagem Naval','icone':'ouro',
        'efeito':'+3 força e defesa naval','descricao':'Prioriza couraça, artilharia e domínio dos mares.',
        'modificadores':[{'atributo':'forca','operacao':'somar','valor':3,'escopo':'unidade','tags_alvo':['naval']},
                         {'atributo':'defesa','operacao':'somar','valor':3,'escopo':'unidade','tags_alvo':['naval']}]},
})

GOVERNOS.update({
    'Monarquia constitucional': {'nome':'Monarquia constitucional','vagas':5,
        'efeito':'+2 ciência, +2 cultura e +1 felicidade por cidade','icone':'ciencia',
        'requisitos':[{'tipo':'tecnologia','id':'Iluminismo'},{'tipo':'tecnologia','id':'Nacionalismo'}],
        'modificadores':[{'atributo':'ciencia_por_turno','valor':2,'escopo':'jogador','operacao':'somar'},
                         {'atributo':'cultura_por_turno','valor':2,'escopo':'jogador','operacao':'somar'},
                         {'atributo':'felicidade_por_turno','valor':1,'escopo':'jogador','operacao':'somar'}]},
    'República industrial': {'nome':'República industrial','vagas':5,'efeito':'+3 produção e +3 ouro por cidade','icone':'producao',
        'requisitos':[{'tipo':'tecnologia','id':'Industrialização'},{'tipo':'tecnologia','id':'Ferrovias'}],
        'modificadores':[{'atributo':'producao_por_turno','valor':3,'escopo':'jogador','operacao':'somar'},
                         {'atributo':'ouro_por_turno','valor':3,'escopo':'jogador','operacao':'somar'}]},
    'Estado nacional': {'nome':'Estado nacional','vagas':5,'efeito':'+3 produção e +3 lealdade por cidade','icone':'lealdade',
        'requisitos':[{'tipo':'tecnologia','id':'Nacionalismo'},{'tipo':'tecnologia','id':'Ferrovias'}],
        'modificadores':[{'atributo':'producao_por_turno','valor':3,'escopo':'jogador','operacao':'somar'},
                         {'atributo':'lealdade_por_turno','valor':3,'escopo':'jogador','operacao':'somar'}]},
})

# Conteúdo Renascentista v0.42: pólvora, oceano, imprensa e centralização.
UNIDADES.update({
    'Mosqueteiro': {'nome':'Mosqueteiro','sigla':'MO','letra':'M','marcador':'M!','icone':'M','movimento':1,'dominio':'terra',
        'custo_producao':68,'tecnologia':'Exércitos Permanentes','era':'Renascentista','requisitos':[],'populacao_min':0,
        'consome_populacao':0,'melhorias_max':0,'capacidade_transporte':0,'forca':36,'defesa':30,'vida_max':100,
        'alcance':1,'classe':'corpo_a_corpo','tags':['militar','terrestre','corpo_a_corpo','polvora','renascentista'],
        'manutencao_ouro':3,'obsolescencia':{'substituido_por':None,'tecnologia':None},'arte_procedural':True},
    'Arcabuzeiro': {'nome':'Arcabuzeiro','sigla':'AB','letra':'A','marcador':'A>','icone':'A','movimento':1,'dominio':'terra',
        'custo_producao':62,'tecnologia':'Pólvora','era':'Renascentista','requisitos':[],'populacao_min':0,'consome_populacao':0,
        'melhorias_max':0,'capacidade_transporte':0,'forca':32,'defesa':16,'vida_max':100,'alcance':2,'classe':'distancia',
        'tags':['militar','terrestre','distancia','polvora','renascentista'],'manutencao_ouro':3,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'arte_procedural':True},
    'Couraceiro': {'nome':'Couraceiro','sigla':'CU','letra':'C','marcador':'C!','icone':'C','movimento':2,'dominio':'terra',
        'custo_producao':72,'tecnologia':'Exércitos Permanentes','era':'Renascentista','requisitos':[],'populacao_min':0,
        'consome_populacao':0,'melhorias_max':0,'capacidade_transporte':0,'forca':39,'defesa':28,'vida_max':100,
        'alcance':1,'classe':'cavalaria','tags':['militar','terrestre','cavalaria','mobilidade','polvora','renascentista'],
        'manutencao_ouro':3,'obsolescencia':{'substituido_por':None,'tecnologia':None},'arte_procedural':True},
    'Canhão': {'nome':'Canhão','sigla':'CN','letra':'C','marcador':'C=','icone':'C','movimento':1,'dominio':'terra',
        'custo_producao':76,'tecnologia':'Balística','era':'Renascentista','requisitos':[],'populacao_min':0,
        'consome_populacao':0,'melhorias_max':0,'capacidade_transporte':0,'forca':37,'defesa':13,'vida_max':100,
        'alcance':3,'classe':'cerco','tags':['militar','terrestre','distancia','cerco','polvora','renascentista'],
        'manutencao_ouro':3,'obsolescencia':{'substituido_por':None,'tecnologia':None},'arte_procedural':True},
    'Caravela': {'nome':'Caravela','sigla':'CR','letra':'C','marcador':'C≈','icone':'C','movimento':5,'dominio':'mar',
        'custo_producao':70,'tecnologia':'Cartografia','era':'Renascentista','requisitos':[{'tipo':'costeira'}],
        'populacao_min':0,'consome_populacao':0,'melhorias_max':0,'capacidade_transporte':2,'forca':29,'defesa':25,
        'vida_max':100,'alcance':1,'classe':'naval','tags':['militar','naval','transporte','trabalho_naval','oceanico','renascentista'],
        'manutencao_ouro':3,'obsolescencia':{'substituido_por':None,'tecnologia':None},
        'transporta_dominios':['terra'],'arte_procedural':True},
})

CONSTRUCOES.update({
    'Teatro': {'nome':'Teatro','sigla':'TE','custo_producao':66,'tecnologia':'Humanismo','era':'Renascentista',
        'requisitos':[{'tipo':'construcao','id':'Arena'}],'tags':['cidade','renascentista','cultura','felicidade'],'manutencao_ouro':3,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'modificadores':[
            {'atributo':'felicidade_por_turno','operacao':'somar','valor':3,'escopo':'cidade'}],'arte_procedural':True},
    'Tipografia': {'nome':'Tipografia','sigla':'TI','custo_producao':70,'tecnologia':'Imprensa','era':'Renascentista',
        'requisitos':[{'tipo':'construcao','id':'Universidade'}],'tags':['cidade','renascentista','ciencia','cultura'],'manutencao_ouro':3,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'modificadores':[
            {'atributo':'ciencia_por_turno','operacao':'somar','valor':3,'escopo':'cidade'}],'arte_procedural':True},
    'Banco': {'nome':'Banco','sigla':'BA','custo_producao':72,'tecnologia':'Bancos','era':'Renascentista',
        'requisitos':[{'tipo':'construcao','id':'Casa da Moeda'}],'tags':['cidade','renascentista','ouro'],'manutencao_ouro':3,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'modificadores':[
            {'atributo':'ouro_por_turno','operacao':'somar','valor':5,'escopo':'cidade'}],'arte_procedural':True},
    'Observatório': {'nome':'Observatório','sigla':'OB','custo_producao':74,'tecnologia':'Astronomia','era':'Renascentista',
        'requisitos':[{'tipo':'construcao','id':'Universidade'}],'tags':['cidade','renascentista','ciencia'],'manutencao_ouro':3,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'modificadores':[
            {'atributo':'ciencia_por_turno','operacao':'somar','valor':5,'escopo':'cidade'}],'arte_procedural':True},
    'Fortaleza': {'nome':'Fortaleza','sigla':'FO','custo_producao':78,'tecnologia':'Pólvora','era':'Renascentista',
        'requisitos':[{'tipo':'construcao','id':'Castelo'}],'tags':['cidade','renascentista','defesa'],'manutencao_ouro':3,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'modificadores':[],
        'resistencia_bonus':60,'defesa_urbana':8,'arte_procedural':True},
    'Doca': {'nome':'Doca','sigla':'DO','custo_producao':74,'tecnologia':'Engenharia Naval','era':'Renascentista',
        'requisitos':[{'tipo':'costeira'},{'tipo':'construcao','id':'Porto'}],'tags':['cidade','renascentista','ouro','producao','naval'],'manutencao_ouro':3,
        'obsolescencia':{'substituido_por':None,'tecnologia':None},'modificadores':[
            {'atributo':'ouro_por_turno','operacao':'somar','valor':3,'escopo':'cidade'},
            {'atributo':'producao_por_turno','operacao':'somar','valor':2,'escopo':'cidade'}],'arte_procedural':True},
})

TECNOLOGIAS.update({
    'Humanismo': {'nome':'Humanismo','era':'Renascentista','pre_requisitos':['Escolástica','Administração Real'],
        'custo_ciencia':44,'desbloqueia_construcoes':['Teatro'],'tags':['cultura','sociedade'],'arte_procedural':True},
    'Imprensa': {'nome':'Imprensa','era':'Renascentista','pre_requisitos':['Humanismo','Escolástica'],
        'custo_ciencia':48,'desbloqueia_construcoes':['Tipografia'],'tags':['ciencia','cultura'],'arte_procedural':True},
    'Bancos': {'nome':'Bancos','era':'Renascentista','pre_requisitos':['Guildas','Administração Real'],
        'custo_ciencia':46,'desbloqueia_construcoes':['Banco'],'tags':['economia','ouro'],'arte_procedural':True},
    'Cartografia': {'nome':'Cartografia','era':'Renascentista','pre_requisitos':['Navegação Medieval','Escolástica'],
        'custo_ciencia':44,'desbloqueia_unidades':['Caravela'],'tags':['naval','ciencia'],'arte_procedural':True},
    'Astronomia': {'nome':'Astronomia','era':'Renascentista','pre_requisitos':['Cartografia','Humanismo'],
        'custo_ciencia':50,'desbloqueia_construcoes':['Observatório'],'tags':['ciencia','naval'],'arte_procedural':True},
    'Pólvora': {'nome':'Pólvora','era':'Renascentista','pre_requisitos':['Fortificações','Bestas'],
        'custo_ciencia':48,'desbloqueia_unidades':['Arcabuzeiro'],'desbloqueia_construcoes':['Fortaleza'],
        'tags':['militar','polvora','defesa'],'arte_procedural':True},
    'Balística': {'nome':'Balística','era':'Renascentista','pre_requisitos':['Pólvora','Fortificações'],
        'custo_ciencia':52,'desbloqueia_unidades':['Canhão'],'tags':['militar','cerco','polvora'],'arte_procedural':True},
    'Engenharia Naval': {'nome':'Engenharia Naval','era':'Renascentista','pre_requisitos':['Cartografia','Guildas'],
        'custo_ciencia':52,'desbloqueia_construcoes':['Doca'],'tags':['naval','producao'],'arte_procedural':True},
    'Exércitos Permanentes': {'nome':'Exércitos Permanentes','era':'Renascentista','pre_requisitos':['Pólvora','Feudalismo'],
        'custo_ciencia':56,'desbloqueia_unidades':['Mosqueteiro','Couraceiro'],'tags':['militar','sociedade'],'arte_procedural':True},
    'Estado Centralizado': {'nome':'Estado Centralizado','era':'Renascentista',
        'pre_requisitos':['Imprensa','Bancos','Exércitos Permanentes'],'custo_ciencia':58,
        'tags':['governo','sociedade'],'modificadores':[{'atributo':'lealdade_por_turno','operacao':'somar','valor':1,'escopo':'jogador'}],
        'arte_procedural':True},
})

POLITICAS.update({
    'Mecenato': {'nome':'Mecenato','tecnologia':'Humanismo','icone':'felicidade','efeito':'+2 felicidade e +1 cultura por cidade',
        'descricao':'Financia artistas e instituições cívicas.','modificadores':[
            {'atributo':'felicidade_por_turno','operacao':'somar','valor':2,'escopo':'jogador'},
            {'atributo':'cultura_por_turno','operacao':'somar','valor':1,'escopo':'jogador'}]},
    'Livre investigação': {'nome':'Livre investigação','tecnologia':'Astronomia','icone':'ciencia','efeito':'+3 ciência por cidade',
        'descricao':'Protege observação, cálculo e debate científico.','modificadores':[
            {'atributo':'ciencia_por_turno','operacao':'somar','valor':3,'escopo':'jogador'}]},
    'Companhias mercantis': {'nome':'Companhias mercantis','tecnologia':'Bancos','icone':'ouro','efeito':'+3 ouro por cidade',
        'descricao':'Organiza capital e comércio de longa distância.','modificadores':[
            {'atributo':'ouro_por_turno','operacao':'somar','valor':3,'escopo':'jogador'}]},
    'Exército permanente': {'nome':'Exército permanente','tecnologia':'Exércitos Permanentes','icone':'producao',
        'efeito':'+3 produção por cidade e −1 manutenção militar','descricao':'Mantém tropas profissionais e arsenais regulares.',
        'modificadores':[{'atributo':'producao_por_turno','operacao':'somar','valor':3,'escopo':'jogador'},
                         {'atributo':'manutencao_militar','operacao':'somar','valor':-1,'escopo':'jogador'}]},
    'Doutrina oceânica': {'nome':'Doutrina oceânica','tecnologia':'Engenharia Naval','icone':'ouro',
        'efeito':'+2 força e defesa naval','descricao':'Profissionaliza frotas de águas profundas.',
        'modificadores':[{'atributo':'forca','operacao':'somar','valor':2,'escopo':'unidade','tags_alvo':['naval']},
                         {'atributo':'defesa','operacao':'somar','valor':2,'escopo':'unidade','tags_alvo':['naval']}]},
})

GOVERNOS.update({
    'Monarquia absoluta': {'nome':'Monarquia absoluta','vagas':4,'efeito':'+3 produção e +2 lealdade por cidade','icone':'producao',
        'requisitos':[{'tipo':'tecnologia','id':'Estado Centralizado'},{'tipo':'tecnologia','id':'Exércitos Permanentes'}],
        'modificadores':[{'atributo':'producao_por_turno','valor':3,'escopo':'jogador','operacao':'somar'},
                         {'atributo':'lealdade_por_turno','valor':2,'escopo':'jogador','operacao':'somar'}]},
    'República cívica': {'nome':'República cívica','vagas':4,'efeito':'+2 ciência, +1 cultura e +1 felicidade por cidade','icone':'ciencia',
        'requisitos':[{'tipo':'tecnologia','id':'Estado Centralizado'},{'tipo':'tecnologia','id':'Humanismo'}],
        'modificadores':[{'atributo':'ciencia_por_turno','valor':2,'escopo':'jogador','operacao':'somar'},
                         {'atributo':'cultura_por_turno','valor':1,'escopo':'jogador','operacao':'somar'},
                         {'atributo':'felicidade_por_turno','valor':1,'escopo':'jogador','operacao':'somar'}]},
    'Império mercantil': {'nome':'Império mercantil','vagas':4,'efeito':'+3 ouro e +1 produção por cidade','icone':'ouro',
        'requisitos':[{'tipo':'tecnologia','id':'Estado Centralizado'},{'tipo':'tecnologia','id':'Bancos'},
                     {'tipo':'tecnologia','id':'Cartografia'}],
        'modificadores':[{'atributo':'ouro_por_turno','valor':3,'escopo':'jogador','operacao':'somar'},
                         {'atributo':'producao_por_turno','valor':1,'escopo':'jogador','operacao':'somar'}]},
})

for _origem,_destino,_tecnologia,_custo in (
    ('Homem de Armas','Mosqueteiro','Exércitos Permanentes',45),('Besteiro','Arcabuzeiro','Pólvora',42),
    ('Cavaleiro','Couraceiro','Exércitos Permanentes',48),('Trabuco','Canhão','Balística',46),
    ('Coca','Caravela','Cartografia',44)):
    UNIDADES[_origem]['modernizacao']={'destino':_destino,'tecnologia':_tecnologia,'custo_ouro':_custo}
    UNIDADES[_origem]['obsolescencia']={'substituido_por':_destino,'tecnologia':_tecnologia}

# Cadeias de obsolescência e modernização industriais, aplicadas após as definições renascentistas.
for _origem,_destino,_tecnologia,_custo in (
    ('Mosqueteiro','Fuzileiro','Nacionalismo',58),('Arcabuzeiro','Metralhadora','Produção em Massa',62),
    ('Couraceiro','Cavalaria Moderna','Nacionalismo',60),('Canhão','Artilharia','Artilharia Industrial',64),
    ('Caravela','Encouraçado','Blindagem Naval',66)):
    UNIDADES[_origem]['modernizacao']={'destino':_destino,'tecnologia':_tecnologia,'custo_ouro':_custo}
    UNIDADES[_origem]['obsolescencia']={'substituido_por':_destino,'tecnologia':_tecnologia}

# Cadeias finais de obsolescência e modernização contemporâneas.
for _origem,_destino,_tecnologia,_custo in (
    ('Fuzileiro','Infantaria Mecanizada','Guerra Moderna',78),
    ('Metralhadora','Forças Especiais','Operações Especiais',76),
    ('Cavalaria Moderna','Tanque','Combustão',82),
    ('Artilharia','Artilharia de Foguetes','Foguetes',84),
    ('Encouraçado','Cruzador','Globalização',86)):
    UNIDADES[_origem]['modernizacao']={'destino':_destino,'tecnologia':_tecnologia,'custo_ouro':_custo}
    UNIDADES[_origem]['obsolescencia']={'substituido_por':_destino,'tecnologia':_tecnologia}

# 0.65: institutions alter real economic and institutional systems beyond city yields.
# All effects are shared by human and AI and are listed in the corresponding UI.
_EFEITOS_GOVERNOS={
    'Monarquia':({'administracao_pct':-15},'−15% administração territorial'),
    'Oligarquia':({'treinamento_pct':-10,'administracao_pct':10},'−10% custo militar; +10% administração'),
    'República':({'comercio_externo':1},'+1 ouro por caravana internacional enviada'),
    'Monarquia feudal':({'administracao_pct':-25,'comercio_externo':-1},'−25% administração; −1 ouro por caravana internacional enviada'),
    'Teocracia':({'difusao_custo':-4,'difusao_ativa':5},'−4 fé por difusão; +5 pressão ativa'),
    'República mercantil':({'comercio_externo':1,'caravana_custo':-2},'+1 ouro externo; −2 ouro para despachar'),
    'Monarquia absoluta':({'administracao_pct':-25,'treinamento_pct':-10},'−25% administração; −10% custo militar'),
    'República cívica':({'cultura_rota':3},'+3 influência cultural por rota internacional'),
    'Império mercantil':({'comercio_externo':2,'caravana_custo':-2},'+2 ouro externo; −2 ouro para despachar'),
    'Monarquia constitucional':({'administracao_pct':-15,'cultura_rota':2},'−15% administração; +2 cultura por rota internacional'),
    'República industrial':({'comercio_externo':2},'+2 ouro por caravana internacional enviada'),
    'Estado nacional':({'treinamento_pct':-15,'administracao_pct':-10},'−15% custo militar; −10% administração'),
    'Democracia liberal':({'cultura_rota':4,'comercio_externo':1},'+4 influência por rota internacional; +1 ouro externo'),
    'Estado social':({'administracao_pct':-20,'difusao_custo':-2},'−20% administração; −2 fé por difusão'),
    'Tecnocracia':({'treinamento_pct':-10,'administracao_pct':-15},'−10% custo militar; −15% administração'),
}
_EFEITOS_POLITICAS={
    'Mercantilismo':({'caravana_custo':-2},'−2 ouro para despachar'),
    'Vassalagem':({'administracao_pct':-10},'−10% administração'),
    'Companhias mercantis':({'comercio_externo':1},'+1 ouro por caravana internacional enviada'),
    'Liberalismo econômico':({'caravana_custo':-2},'−2 ouro para despachar'),
    'Economia global':({'comercio_externo':1,'cultura_rota':2},'+1 ouro externo; +2 influência por rota'),
    'Cultos comunitários':({'difusao_custo':-2},'−2 fé por difusão'),
    'Escolástica monástica':({'difusao_ativa':3},'+3 pressão na difusão ativa'),
    'Mecenato':({'cultura_rota':2},'+2 influência cultural por rota internacional'),
    'Liberdade de imprensa':({'cultura_rota':3},'+3 influência cultural por rota internacional'),
    'Mobilização nacional':({'treinamento_pct':-10},'−10% custo de produção militar'),
    'Complexo industrial-militar':({'treinamento_pct':-10},'−10% custo de produção militar'),
}
for _catalogo,_efeitos in ((GOVERNOS,_EFEITOS_GOVERNOS),(POLITICAS,_EFEITOS_POLITICAS)):
    for _nome,(_mecanicas,_explicacao) in _efeitos.items():
        _catalogo[_nome]['estrategia']=_mecanicas
        _catalogo[_nome]['efeito']+='; '+_explicacao
