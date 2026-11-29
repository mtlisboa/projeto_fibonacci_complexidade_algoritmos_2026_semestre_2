from libs.arvore_estructure import NodeFib, buscar_na_arvore, exibir_arvore
from libs.grafic import exibir_grafico

contagem:int = 0

arvore: list[NodeFib] 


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

    contagem += 1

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





array:int = []


for i in range (40):
    contagem = 0
    fib(i)
    array.append(contagem)
    print (f"fib({i}) = {contagem}")

exibir_grafico([array], logaritmico=False)