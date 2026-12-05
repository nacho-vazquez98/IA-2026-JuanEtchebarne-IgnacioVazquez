"""Agente final de COUNTER (C12).

Configuración elegida con los experimentos CNT-004 a CNT-013:
Alpha-Beta a profundidad 4 (la de Stratego), evaluación
W4 = 5·lineas_de_3 + 5·capturas, columnas ordenadas desde el centro y utilidad
ajustada por la distancia al final (``preferir_rapidez``).
Ver ``experimentos/counter/registro.md`` y ``documentación.md``.

Uso, desde ``ConnectFour/``:
    poetry run python agente_final.py            # una partida contra Stratego, con tablero
    poetry run python agente_final.py --sin-tablero

En código:
    from agente_final import crear_agente_final
    agente = crear_agente_final()
"""
import argparse

from busqueda import AgenteBusqueda
from experimentos_busqueda import VARIANTES_ITERACION_4
from heuristicas import FuncionEvaluacion

PESOS_FINALES = VARIANTES_ITERACION_4["W4_l3_5_cap5"]
PROFUNDIDAD_FINAL = 4


def crear_agente_final():
    """Devuelve un agente nuevo con la configuración final; puede jugar como jugador 1 o 2."""
    evaluacion = FuncionEvaluacion(PESOS_FINALES, nombre="W4")
    return AgenteBusqueda(evaluacion, PROFUNDIDAD_FINAL, algoritmo="alfabeta", orden="centro",
                          preferir_rapidez=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--sin-tablero", action="store_true",
                        help="no dibuja el tablero; informa ganador, jugadas y tiempos")
    args = parser.parse_args()
    agente = crear_agente_final()
    if args.sin_tablero:
        from arena import jugar_contra_stratego
        resultado = jugar_contra_stratego(agente)
        tiempos = resultado.tiempos[1]
        print(f"{agente} vs Stratego(2, 4): ganador = jugador {resultado.ganador}")
        print(f"jugadas: {' '.join(map(str, resultado.jugadas))}")
        print(f"tiempo medio por decisión: {sum(tiempos) / len(tiempos):.4f} s; "
              f"nodos por decisión: {agente.acumuladas.nodos / agente.decisiones:.1f}")
    else:
        from connect_four_env import ConnectFourBaseEnv
        from play import play_vs_loaded_agent
        play_vs_loaded_agent(ConnectFourBaseEnv(), agente)


if __name__ == "__main__":
    main()
