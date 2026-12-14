"""Helpers de layout textual, independentes do Pygame."""


def quebrar_texto(texto, fonte, largura_max):
    # Quebra texto pela largura real renderizada, preservando linhas manuais.
    if texto is None:
        return ['']
    resultado=[]
    for paragrafo in str(texto).split('\n'):
        if paragrafo == '':
            resultado.append('')
            continue
        palavras=paragrafo.split(' ')
        linha=''
        for palavra in palavras:
            teste=palavra if not linha else linha+' '+palavra
            if fonte.size(teste)[0] <= largura_max:
                linha=teste
            else:
                if linha:
                    resultado.append(linha)
                if fonte.size(palavra)[0] > largura_max:
                    parte=''
                    for ch in palavra:
                        t=parte+ch
                        if parte and fonte.size(t)[0] > largura_max:
                            resultado.append(parte); parte=ch
                        else:
                            parte=t
                    linha=parte
                else:
                    linha=palavra
        if linha:
            resultado.append(linha)
    return resultado or ['']
