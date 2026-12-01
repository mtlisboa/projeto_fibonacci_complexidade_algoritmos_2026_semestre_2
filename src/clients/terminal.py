"""Menu interativo de terminal, controlado pela variável exit."""
from pathlib import Path

from src.libs import experimento, testes
from src.libs.saida_testes import imprimir


def executar(saida=experimento.PASTA, completo=False) -> int:
    saida = Path(saida).expanduser().resolve()
    exit = False
    while not exit:
        modo = "completo" if completo else "rápido"
        print(f"\nFibonacci — experimento de complexidade\nModo: {modo}\nResultados: {saida}")
        print("\n1. Executar experimento\n2. Alternar modo rápido/completo\n3. Executar testes\n0. Sair")
        try:
            opcao = input("\nEscolha uma opção: ").strip()
            if opcao == "0":
                exit = True
            elif opcao == "1":
                try:
                    pasta = experimento.executar_experimento(saida=saida, completo=completo)
                    print(f"\nExecução concluída: {pasta}")
                except Exception as erro:
                    print(f"\nNão foi possível concluir o experimento: {erro}")
            elif opcao == "2":
                completo = not completo
            elif opcao == "3":
                try:
                    resultado = testes.executar_testes(progresso=imprimir)
                    if not resultado.sucesso:
                        print(f"Código de saída dos testes: {resultado.codigo_saida}")
                except Exception as erro:
                    print(f"\nNão foi possível executar os testes: {erro}")
            else:
                print("Opção inválida. Escolha 1, 2, 3 ou 0.")
        except EOFError:
            exit = True
        except KeyboardInterrupt:
            print("\nExecução interrompida.")
            exit = True
    print("Cliente de terminal encerrado.")
    return 0
