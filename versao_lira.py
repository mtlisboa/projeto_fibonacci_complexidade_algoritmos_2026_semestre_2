from libs.arvore_estructure import NodeFib, buscar_na_arvore, exibir_arvore
from libs.grafic import exibir_grafico

contagem:int = 0

 



def fib( n:int) -> int: 
    global contagem 
    
    if (n <= 1): 
        contagem += 1  
        return n;
    
 
    contagem += 1
    return fib(n - 1) + fib(n - 2)
    
    
    









def fib_registrado_three(n: int, no: NodeFib) -> int:
    global contagem

    if (n <= 1):
        contagem += 1
        no.result = n
        return n

    contagem += 3

    no.left = NodeFib(n - 1)
    no.right = NodeFib(n - 2)

    recursive = fib_registrado_three(n - 1, no.left) + fib_registrado_three(n - 2, no.right)

    no.result = recursive
    
    return recursive







def fibonacci_arvore(n):
    no = NodeFib(n)

    if n > 1:
        no.left = fibonacci_arvore(n - 1)
        no.right = fibonacci_arvore(n - 2)

    return no




contagem_memoria_1: int = 0
memoria_1: dict[int, int] = {}


def fib_memoria_1(n: int) -> int:
    global contagem_memoria_1
    global memoria_1

    contagem_memoria_1 += 1

    if n <= 1:
        return n

    x1: int
    x2: int

    if n - 1 in memoria_1:
        x1 = memoria_1[n - 1]
    else:
        x1 = fib_memoria_1(n - 1)
        memoria_1[n - 1] = x1

    if n - 2 in memoria_1:
        x2 = memoria_1[n - 2]
    else:
        x2 = fib_memoria_1(n - 2)
        memoria_1[n - 2] = x2

    return x1 + x2


contagem_memoria_2: int = 0
memoria_2: dict[int, int] = {}


def fib_memoria_2(n: int) -> int:
    global contagem_memoria_2
    global memoria_2

    contagem_memoria_2 += 1

    if n in memoria_2:
        return memoria_2[n]

    if n <= 1:
        return n

    memoria_2[n] = (
        fib_memoria_2(n - 1) +
        fib_memoria_2(n - 2)
    )

    return memoria_2[n]


entrada = 10

fib(entrada)
fib_memoria_1(entrada)
fib_memoria_2(entrada)

print("\n \n entrada: ", entrada)
print("\n \n contagem de chamadas: ", contagem)
print("\n \n contagem de chamadas com memoria_1: ", contagem_memoria_1)
print("\n \n contagem de chamadas com memoria_2: ", contagem_memoria_2)