class Banco:
    def __init__(self, saldos):
        self.saldos = saldos
        self.hechas = set()

    def saldo(self, c):
        return self.saldos.get(c, 0)

    def transferir(self, id, origen, destino, importe):
        if id in self.hechas:
            return False
        self.hechas.add(id)
        if importe < 0 or self.saldos[origen] < importe:
            raise ValueError("saldo insuficiente")
        self.saldos[origen] -= importe
        self.saldos[destino] += importe
        return True
