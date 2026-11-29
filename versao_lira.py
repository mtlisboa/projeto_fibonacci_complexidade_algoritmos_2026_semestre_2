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


raiz = NodeFib(6)

fib_registrado_three(6, raiz )

exibir_arvore(raiz)
print("\n \n contagem de chamadas: ", contagem)