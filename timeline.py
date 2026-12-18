class CalendarioJogo:
    """Calendário provisório do TLC CIV.

    Calendário histórico aproximado, alinhado às cinco eras do jogo.
    """

    def __init__(self):
        self.ano = -4000

    def avancar(self):
        if self.ano < 500:self.ano=min(500,self.ano+75)
        elif self.ano < 1500:self.ano=min(1500,self.ano+25)
        elif self.ano < 1800:self.ano=min(1800,self.ano+10)
        elif self.ano < 2000:self.ano=min(2000,self.ano+5)
        else:
            self.ano += 1
        return self.ano

    def alinhar_era(self,era):
        minimo={'Antiga':-4000,'Medieval':500,'Renascentista':1400,'Industrial':1750,'Contemporânea':1945}.get(era,self.ano)
        self.ano=max(self.ano,minimo)
        return self.ano

    @property
    def texto(self):
        if self.ano < 0:
            return f'{abs(self.ano)} a.C.'
        return f'{self.ano} d.C.'
