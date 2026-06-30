from abc import ABC, abstractmethod
from datetime import datetime

# =========================
# TRANSAÇÕES
# =========================

class Transacao(ABC):

    @abstractmethod
    def registrar(self, conta):
        pass


class Deposito(Transacao):

    def __init__(self, valor):
        self.valor = valor

    def registrar(self, conta):
        if conta.depositar(self.valor):
            conta.historico.adicionar_transacao(self)


class Saque(Transacao):

    def __init__(self, valor):
        self.valor = valor

    def registrar(self, conta):
        if conta.sacar(self.valor):
            conta.historico.adicionar_transacao(self)


# =========================
# HISTÓRICO
# =========================

class Historico:

    def __init__(self):
        self.transacoes = []

    def adicionar_transacao(self, transacao):
        self.transacoes.append({
            "tipo": transacao.__class__.__name__,
            "valor": transacao.valor,
            "data": datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        })


# =========================
# CLIENTES
# =========================

class Cliente:

    def __init__(self, endereco):
        self.endereco = endereco
        self.contas = []

    def realizar_transacao(self, conta, transacao):
        transacao.registrar(conta)

    def adicionar_conta(self, conta):
        self.contas.append(conta)


class PessoaFisica(Cliente):

    def __init__(self, nome, data_nascimento, cpf, endereco):
        super().__init__(endereco)
        self.nome = nome
        self.data_nascimento = data_nascimento
        self.cpf = cpf


# =========================
# CONTAS
# =========================

class Conta:

    def __init__(self, numero, cliente):
        self._saldo = 0
        self.numero = numero
        self.agencia = "0001"
        self.cliente = cliente
        self.historico = Historico()

    @classmethod
    def nova_conta(cls, cliente, numero):
        return cls(numero, cliente)

    @property
    def saldo(self):
        return self._saldo

    def sacar(self, valor):

        if valor <= 0:
            print("Valor inválido.")
            return False

        if valor > self._saldo:
            print("Saldo insuficiente.")
            return False

        self._saldo -= valor
        print("Saque realizado com sucesso.")
        return True

    def depositar(self, valor):

        if valor <= 0:
            print("Valor inválido.")
            return False

        self._saldo += valor
        print("Depósito realizado com sucesso.")
        return True


class ContaCorrente(Conta):

    def __init__(self, numero, cliente, limite=500, limite_saques=3):
        super().__init__(numero, cliente)
        self.limite = limite
        self.limite_saques = limite_saques

    def sacar(self, valor):

        numero_saques = len(
            [
                t for t in self.historico.transacoes
                if t["tipo"] == "Saque"
            ]
        )

        if valor > self.limite:
            print("Valor excede o limite.")
            return False

        if numero_saques >= self.limite_saques:
            print("Limite diário de saques atingido.")
            return False

        return super().sacar(valor)


# =========================
# FUNÇÕES
# =========================

def encontrar_cliente(cpf, clientes):
    for cliente in clientes:
        if cliente.cpf == cpf:
            return cliente
    return None


def recuperar_conta(cliente):
    if not cliente.contas:
        print("Cliente não possui conta.")
        return None

    return cliente.contas[0]


# =========================
# MENU
# =========================

def menu():
    return """
[d] Depositar
[s] Sacar
[e] Extrato
[nc] Nova Conta
[lc] Listar Contas
[nu] Novo Usuário
[q] Sair

=> """


clientes = []
contas = []


while True:

    opcao = input(menu())

    if opcao == "nu":

        cpf = input("CPF: ")

        if encontrar_cliente(cpf, clientes):
            print("Cliente já existe.")
            continue

        nome = input("Nome: ")
        nascimento = input("Data nascimento: ")
        endereco = input("Endereço: ")

        cliente = PessoaFisica(nome, nascimento, cpf, endereco)
        clientes.append(cliente)

        print("Cliente cadastrado.")

    elif opcao == "nc":

        cpf = input("CPF: ")

        cliente = encontrar_cliente(cpf, clientes)

        if not cliente:
            print("Cliente não encontrado.")
            continue

        numero = len(contas) + 1

        conta = ContaCorrente.nova_conta(cliente, numero)

        cliente.adicionar_conta(conta)
        contas.append(conta)

        print("Conta criada.")

    elif opcao == "d":

        cpf = input("CPF: ")

        cliente = encontrar_cliente(cpf, clientes)

        if not cliente:
            print("Cliente não encontrado.")
            continue

        conta = recuperar_conta(cliente)

        valor = float(input("Valor: "))

        transacao = Deposito(valor)

        cliente.realizar_transacao(conta, transacao)

    elif opcao == "s":

        cpf = input("CPF: ")

        cliente = encontrar_cliente(cpf, clientes)

        if not cliente:
            print("Cliente não encontrado.")
            continue

        conta = recuperar_conta(cliente)

        valor = float(input("Valor: "))

        transacao = Saque(valor)

        cliente.realizar_transacao(conta, transacao)

    elif opcao == "e":

        cpf = input("CPF: ")

        cliente = encontrar_cliente(cpf, clientes)

        if not cliente:
            print("Cliente não encontrado.")
            continue

        conta = recuperar_conta(cliente)

        print("\n======== EXTRATO ========")

        if not conta.historico.transacoes:
            print("Nenhuma movimentação.")

        else:
            for transacao in conta.historico.transacoes:
                print(
                    f'{transacao["tipo"]:<10} '
                    f'R$ {transacao["valor"]:.2f} '
                    f'{transacao["data"]}'
                )

        print(f"\nSaldo: R$ {conta.saldo:.2f}")

    elif opcao == "lc":

        print("\n===== CONTAS =====")

        for conta in contas:
            print(f"""
Agência : {conta.agencia}
Conta   : {conta.numero}
Titular : {conta.cliente.nome}
CPF     : {conta.cliente.cpf}
Saldo   : R$ {conta.saldo:.2f}
""")

    elif opcao == "q":
        break

    else:
        print("Opção inválida.")