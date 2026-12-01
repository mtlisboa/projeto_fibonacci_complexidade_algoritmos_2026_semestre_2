import time
from src.libs.arvore_estructure import NodeFib, buscar_na_arvore, exibir_arvore
from src.libs.grafic import exibir_grafico

contagem:int = 0

 



def fib( n:int) -> int: 
    global contagem 
    
    contagem += 1
    
    if (n <= 1): 
        contagem += 1  
        return n;
    
 
    contagem += 6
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







tamanho_do_array_1: int = 0
tamanho_do_array = [0,1]


contagem_memoria_1: int = 0
memoria_1: dict[int, int] = {}


def fib_memoria_1(n: int) -> int:
    global contagem_memoria_1
    global memoria_1
    global tamanho_do_array_1
    
  
    
    
    contagem_memoria_1 += 1
 
    if n <= 1:
        contagem_memoria_1+= 1
        return n

    x1: int
    x2: int
    contagem_memoria_1 += 2
    
    
    contagem_memoria_1 += 1
       
        
    contagem_memoria_1 += 1 
    if n - 2 in memoria_1:
        x2 = memoria_1[n - 2]
        
        contagem_memoria_1 += 2 + len(memoria_1)
    else:
        x2 = fib_memoria_1(n - 2)
        memoria_1[n - 2] = x2
        
        contagem_memoria_1 += 4
        
        
        
        
    if n - 1 in memoria_1:
            x1 = memoria_1[n - 1]
            print(len(memoria_1))
            contagem_memoria_1 += 2 + len(memoria_1)
    else:
            x1 = fib_memoria_1(n - 1)
            memoria_1[n - 1] = x1
            
            contagem_memoria_1 += 4
        
        
    if len(memoria_1) > tamanho_do_array_1:
         tamanho_do_array_1 = len(memoria_1)
         
         print("tamanho do array: ", tamanho_do_array_1)
     
    contagem_memoria_1 += 1
    return x1 + x2


contagem_memoria_2: int = 0
memoria_2: dict[int, int] = {}
tamanho_do_array_2 = 0




def fib_memoria_2(n: int) -> int:
    global contagem_memoria_2
    global memoria_2
    global tamanho_do_array_2
    
  
   
    contagem_memoria_2 += 1
    if n in memoria_2:
       
        contagem_memoria_2 += 1 + len(memoria_2)
        
        return memoria_2[n]
    
        
    contagem_memoria_2 += 1
    if n <= 1:
        contagem_memoria_2 += 1
        return n


    contagem_memoria_2 += 9
    
    memoria_2[n] = (
        fib_memoria_2(n - 1) +
        fib_memoria_2(n - 2)
    )

    if len(memoria_2) > tamanho_do_array_2:
          tamanho_do_array_2 = len(memoria_2)
      
      
    contagem_memoria_2 += 1
    return memoria_2[n]


def resetar_memoria():
    global memoria_1
    global memoria_2
    global tamanho_do_array_1
    global tamanho_do_array_2
    
    memoria_1 = {}
    memoria_2 = {}
    
    tamanho_do_array_1 = 0
    tamanho_do_array_2 = 0





















entrada = 20


inicio_fb = time.perf_counter_ns()
fib(entrada)
fim_fb= time.perf_counter_ns()


inicio_m1 = time.perf_counter_ns()
fib_memoria_1(entrada)
fim_m1 = time.perf_counter_ns()



inicio_m2 = time.perf_counter_ns()
fib_memoria_2(entrada)
fim_m2 = time.perf_counter_ns()

"""µs = microsegundos"""

print("\n \n entrada: ", entrada)
print("\n  contagem de chamadas: ", contagem, "    tempo de execução: ", (fim_fb - inicio_fb)/(10**3), "µs")
print("\n  contagem de chamadas com memoria_1: ", contagem_memoria_1, "   tempo de execução", (fim_m1 - inicio_m1)/(10**3), "µs")
print("\n contagem de chamadas com memoria_2: ", contagem_memoria_2,  "   tempo de execução", (fim_m2 - inicio_m2)/(10**3), "µs")



print("\n \n \n \n tamanhos dos arrays: ", f"\n função memoria 1, tamanho do array:  {tamanho_do_array_1}", f"\n função memoria 2, tamanho do array:  {tamanho_do_array_2}"  )
"""
arrayA = [] 
arrayB = []
arrayC = []

for i in range(entrada):
    resetar_memoria()
    contagem = 0
    fib(i)
    arrayA.append(contagem)
    
for i in range(entrada):
    resetar_memoria()
    contagem_memoria_1=0
    fib_memoria_1(i)
    arrayB.append(contagem_memoria_1)
    
for i in range(entrada):
    resetar_memoria()
    contagem_memoria_2 = 0
    fib_memoria_2(i)
    arrayC.append(contagem_memoria_2)
    
exibir_grafico([arrayA, arrayB, arrayC], logaritmico=True)
"""