"""Búsqueda adversarial para COUNTER (C04, C05 y C06).

Notación del teórico (Juegos alternados, S. Yovine):

- MiniMax: en los nodos MAX juega el agente y en los MIN el oponente. Los
  estados finales valen ``utilidad(s)`` y, al alcanzar la profundidad límite,
  los no finales valen ``Eval(s)``.
- ExpectiMax: los nodos MIN se reemplazan por nodos de azar cuyo valor es
  ``Σ_a π_oponente(s, a) · V(sucesor(s, a))``.
- Alpha-Beta (Russell y Norvig, cap. 5): MiniMax con poda; conserva el valor
  y, con el mismo orden de columnas, la jugada elegida en la raíz.

Los sucesores se generan con ``Board.clone()`` y ``Board.add_tile()`` del
simulador, así la búsqueda aplica exactamente las mismas reglas que el juego,
incluida la captura de fichas.
"""
import math
from dataclasses import dataclass

from agent import Agent
from board import Board
from heuristicas import FuncionEvaluacion, oponente

CELDAS = 6 * 7

ORDEN_NATURAL = (0, 1, 2, 3, 4, 5, 6)
ORDEN_CENTRO = (3, 2, 4, 1, 5, 0, 6)
ORDENES = {"natural": ORDEN_NATURAL, "centro": ORDEN_CENTRO}
ALGORITMOS = ("minimax", "alfabeta", "expectimax")


@dataclass
class Estadisticas:
    """Contadores de una búsqueda.

    ``nodos`` cuenta todos los estados visitados (incluida la raíz) y ``hojas``
    los que se valoraron con ``utilidad`` o ``Eval`` sin expandirse.
    """
    nodos: int = 0
    hojas: int = 0

    def sumar(self, otra):
        self.nodos += otra.nodos
        self.hojas += otra.hojas


def jugador_en_turno(board: Board) -> int:
    """Jugador que mueve en ``board``.

    Cada jugada ocupa exactamente una celda vacía. Las capturas cambian el color
    de fichas ya puestas pero no la cantidad de celdas ocupadas, así que la
    paridad de las celdas ocupadas indica el turno.
    """
    ocupadas = int((board[:] != 0).sum())
    return 1 if ocupadas % 2 == 0 else 2


def acciones_ordenadas(board: Board, orden=ORDEN_NATURAL):
    legales = set(board.get_posible_actions())
    return [a for a in orden if a in legales]


def sucesor(board: Board, accion: int, jugador: int) -> Board:
    hijo = board.clone()
    hijo.add_tile(accion, jugador)
    return hijo


def modelo_uniforme(board: Board, acciones, jugador):
    """``π_oponente`` uniforme: todas las columnas legales con igual probabilidad."""
    p = 1 / len(acciones)
    return [p] * len(acciones)


def modelo_epsilon_greedy(evaluacion: FuncionEvaluacion, epsilon: float):
    """``π_oponente`` ε-greedy a un paso.

    Con probabilidad ``1 - epsilon`` el oponente juega la respuesta que minimiza
    ``evaluacion`` desde el punto de vista del agente (si hay empate, se reparte
    entre las empatadas) y con probabilidad ``epsilon`` juega al azar uniforme.
    ``epsilon = 1`` reproduce ``modelo_uniforme``.
    """
    if not 0 <= epsilon <= 1:
        raise ValueError("epsilon debe estar entre 0 y 1")

    def modelo(board, acciones, jugador):
        agente = oponente(jugador)
        valores = [evaluacion(sucesor(board, a, jugador), agente) for a in acciones]
        peor = min(valores)
        mejores = [v == peor for v in valores]
        n, k = len(acciones), sum(mejores)
        return [epsilon / n + ((1 - epsilon) / k if m else 0.0) for m in mejores]

    modelo.epsilon = epsilon
    return modelo


class Buscador:
    """Calcula el valor de un estado para ``jugador`` (MAX) con profundidad acotada."""

    def __init__(self, evaluacion: FuncionEvaluacion, jugador: int, orden=ORDEN_NATURAL,
                 modelo_oponente=modelo_uniforme, preferir_rapidez=False):
        self.evaluacion = evaluacion
        self.jugador = jugador
        self.orden = tuple(orden)
        self.modelo_oponente = modelo_oponente
        self.preferir_rapidez = preferir_rapidez
        self.estadisticas = Estadisticas()
        self._profundidad_total = 0

    def _hoja(self, board, profundidad):
        if board.is_final() or profundidad == 0:
            self.estadisticas.hojas += 1
            valor = self.evaluacion(board, self.jugador)
            if self.preferir_rapidez and board.is_final() and valor != 0:
                valor = self._ajustar_por_distancia(valor, self._profundidad_total - profundidad)
            return True, valor
        return False, None

    @staticmethod
    def _ajustar_por_distancia(valor, jugadas):
        """Victoria más cercana vale más; derrota más lejana, menos negativa.

        Se suma ``CELDAS + 1 - jugadas`` (siempre positivo, porque una partida
        tiene a lo sumo 42 jugadas) al valor absoluto de la utilidad. Así el
        valor ajustado nunca queda por debajo de ``UTILIDAD_VICTORIA`` y se
        mantiene ``Eval(ganar) > Eval(s no final) > Eval(perder)``.
        """
        extra = CELDAS + 1 - jugadas
        return valor + extra if valor > 0 else valor - extra

    # --- MiniMax --------------------------------------------------------------

    def minimax(self, board, profundidad, en_turno):
        self.estadisticas.nodos += 1
        es_hoja, valor = self._hoja(board, profundidad)
        if es_hoja:
            return valor
        siguiente = oponente(en_turno)
        valores = (self.minimax(sucesor(board, a, en_turno), profundidad - 1, siguiente)
                   for a in acciones_ordenadas(board, self.orden))
        return max(valores) if en_turno == self.jugador else min(valores)

    # --- Alpha-Beta -----------------------------------------------------------

    def alfabeta(self, board, profundidad, en_turno, alfa=-math.inf, beta=math.inf):
        self.estadisticas.nodos += 1
        es_hoja, valor = self._hoja(board, profundidad)
        if es_hoja:
            return valor
        siguiente = oponente(en_turno)
        if en_turno == self.jugador:
            valor = -math.inf
            for a in acciones_ordenadas(board, self.orden):
                valor = max(valor, self.alfabeta(sucesor(board, a, en_turno), profundidad - 1,
                                                 siguiente, alfa, beta))
                if valor >= beta:
                    return valor
                alfa = max(alfa, valor)
            return valor
        valor = math.inf
        for a in acciones_ordenadas(board, self.orden):
            valor = min(valor, self.alfabeta(sucesor(board, a, en_turno), profundidad - 1,
                                             siguiente, alfa, beta))
            if valor <= alfa:
                return valor
            beta = min(beta, valor)
        return valor

    # --- ExpectiMax -----------------------------------------------------------

    def expectimax(self, board, profundidad, en_turno):
        self.estadisticas.nodos += 1
        es_hoja, valor = self._hoja(board, profundidad)
        if es_hoja:
            return valor
        siguiente = oponente(en_turno)
        acciones = acciones_ordenadas(board, self.orden)
        valores = [self.expectimax(sucesor(board, a, en_turno), profundidad - 1, siguiente)
                   for a in acciones]
        if en_turno == self.jugador:
            return max(valores)
        probabilidades = self.modelo_oponente(board, acciones, en_turno)
        return sum(p * v for p, v in zip(probabilidades, valores))

    # --- Decisión en la raíz --------------------------------------------------

    def decidir(self, board, profundidad, algoritmo):
        """Devuelve ``(accion, valor, valores_por_accion)`` para el jugador MAX en ``board``.

        Se elige la primera acción de máximo valor según ``self.orden``. Con
        Alpha-Beta la ventana de la raíz se va cerrando, así que los valores de
        las acciones no elegidas pueden ser solo cotas superiores; el valor y la
        acción elegidos coinciden con MiniMax.
        """
        if algoritmo not in ALGORITMOS:
            raise ValueError(f"Algoritmo desconocido: {algoritmo!r}")
        if profundidad < 1:
            raise ValueError("La profundidad debe ser al menos 1")
        if board.is_final():
            raise ValueError("El tablero ya es final")
        self._profundidad_total = profundidad
        self.estadisticas.nodos += 1
        siguiente = oponente(self.jugador)
        mejor_accion, mejor_valor, valores = None, -math.inf, {}
        for a in acciones_ordenadas(board, self.orden):
            hijo = sucesor(board, a, self.jugador)
            if algoritmo == "minimax":
                v = self.minimax(hijo, profundidad - 1, siguiente)
            elif algoritmo == "alfabeta":
                v = self.alfabeta(hijo, profundidad - 1, siguiente, alfa=mejor_valor)
            else:
                v = self.expectimax(hijo, profundidad - 1, siguiente)
            valores[a] = v
            if v > mejor_valor:
                mejor_accion, mejor_valor = a, v
        return mejor_accion, mejor_valor, valores


class AgenteBusqueda(Agent):
    """Agente de COUNTER con MiniMax, Alpha-Beta o ExpectiMax.

    Deduce su número de jugador del tablero (``jugador_en_turno``), así que
    juega bien tanto si empieza como si no. Guarda las estadísticas de la
    última decisión y las acumuladas de todas sus decisiones.
    """

    def __init__(self, evaluacion: FuncionEvaluacion, profundidad: int, algoritmo="alfabeta",
                 orden="centro", modelo_oponente=modelo_uniforme, preferir_rapidez=False):
        if algoritmo not in ALGORITMOS:
            raise ValueError(f"Algoritmo desconocido: {algoritmo!r}")
        if isinstance(profundidad, bool) or not isinstance(profundidad, int) or profundidad < 1:
            raise ValueError("La profundidad debe ser un entero mayor o igual que 1")
        self.evaluacion = evaluacion
        self.profundidad = profundidad
        self.algoritmo = algoritmo
        self.orden = ORDENES[orden] if isinstance(orden, str) else tuple(orden)
        self.modelo_oponente = modelo_oponente
        self.preferir_rapidez = preferir_rapidez
        self.jugador = None
        self.ultima = Estadisticas()
        self.acumuladas = Estadisticas()
        self.decisiones = 0
        self.ultimo_valor = None

    def next_action(self, obs: Board):
        self.jugador = jugador_en_turno(obs)
        buscador = Buscador(self.evaluacion, self.jugador, self.orden, self.modelo_oponente,
                            self.preferir_rapidez)
        accion, valor, _ = buscador.decidir(obs, self.profundidad, self.algoritmo)
        self.ultima = buscador.estadisticas
        self.acumuladas.sumar(buscador.estadisticas)
        self.decisiones += 1
        self.ultimo_valor = valor
        return accion

    def heuristic_utility(self, board: Board):
        jugador = self.jugador or jugador_en_turno(board)
        return self.evaluacion(board, jugador)

    def __repr__(self):
        return (f"AgenteBusqueda({self.algoritmo}, d={self.profundidad}, "
                f"{self.evaluacion.nombre}, orden={self.orden}, rapidez={self.preferir_rapidez})")
