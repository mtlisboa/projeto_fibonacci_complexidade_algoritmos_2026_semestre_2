from libs.arvore_estructure import NodeFib, buscar_na_arvore, exibir_arvore
from libs.grafic import exibir_grafico

contagem:int = 0

 



def fib( n:int) -> int: 
    global contagem 
    
    if (n <= 1): 
        contagem += 2  
        return n;
    
 
    contagem += 7
    return fib(n - 1) + fib(n - 2)
    
    
    









def fib_registrado_three(n: int, no: NodeFib) -> int:
    global contagem

    if (n <= 1):
        contagem += 2
        no.result = n
        return n

    contagem += 7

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


def _fib_memoria_1(n: int) -> int:
    global contagem_memoria_1
    global memoria_1

    

    if n <= 1:
        contagem_memoria_1+= 2
        return n

    x1: int
    x2: int
    contagem_memoria_1 += 2

    if n - 1 in memoria_1:
        x1 = memoria_1[n - 1]
        
        contagem_memoria_1 += 3 + memoria_1.__len__()
    else:
        x1 = _fib_memoria_1(n - 1)
        memoria_1[n - 1] = x1
        
        contagem_memoria_1 += 4

    if n - 2 in memoria_1:
        x2 = memoria_1[n - 2]
        
        contagem_memoria_1 += 3 + memoria_1.__len__()
    else:
        x2 = _fib_memoria_1(n - 2)
        memoria_1[n - 2] = x2
        
        contagem_memoria_1 += 4

    contagem_memoria_1 += 1
    return x1 + x2


contagem_memoria_2: int = 0
memoria_2: dict[int, int] = {}


def _fib_memoria_2(n: int) -> int:
    global contagem_memoria_2
    global memoria_2

   

    if n in memoria_2:
        
        contagem_memoria_2 += 2 + memoria_2.__len__()
        
        return memoria_2[n]
        

    if n <= 1:
        contagem_memoria_2 += 2
        return n


    contagem_memoria_2 +=3
    
    memoria_2[n] = (
        _fib_memoria_2(n - 1) +
        _fib_memoria_2(n - 2)
    )


    contagem_memoria_2 += 1
    return memoria_2[n]


def fib_memoria_1(n: int) -> int:
    global memoria_1
    memoria_1 = {}
    return _fib_memoria_1(n)


def fib_memoria_2(n: int) -> int:
    global memoria_2
    memoria_2 = {}
    return _fib_memoria_2(n)


entrada = 10

fib(entrada)
fib_memoria_1(entrada)
fib_memoria_2(entrada)

print("\n \n entrada: ", entrada)
print("\n \n contagem de chamadas: ", contagem)
print("\n \n contagem de chamadas com memoria_1: ", contagem_memoria_1)
print("\n \n contagem de chamadas com memoria_2: ", contagem_memoria_2)