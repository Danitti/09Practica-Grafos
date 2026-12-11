"""Práctica 09 · Grafos: una red social.

La red es un grafo NO dirigido y SIN pesos: cada persona es un vértice y cada
amistad una arista. Se guarda como LISTA DE ADYACENCIA (la representación por
defecto del tema 6), con los nombres traducidos a números UNA sola vez:

    self._nombres[i]   nombre de la persona i                   (número -> nombre)
    self._indice[n]    número de la persona con nombre n        (nombre -> número)
    self._ady[i]       números de los amigos de i, en el orden en que se añadieron
    self._m            número de amistades (aristas)

Invariante (grafo simple y no dirigido):
    1. v aparece en self._ady[u]  <=>  u aparece en self._ady[v]
    2. nadie aparece en su propia lista (sin lazos)
    3. nadie aparece dos veces en la misma lista (sin multiaristas)
    4. self._m == (suma de las longitudes de las listas) / 2

Fuera de la clase todo son nombres; dentro, todo son enteros 0..n-1.
"""

# Importa deque para usar una pila o una cola con operaciones eficientes en sus extremos.
from collections import deque


class RedSocial:
    # ------------------------------------------------------------------ dado
    def __init__(self, personas=(), amistades=()):
        self._nombres = []
        self._indice = {}
        self._ady = []
        self._m = 0
        for p in personas:
            self.anadir_persona(p)
        for a, b in amistades:
            self.anadir_amistad(a, b)

    def anadir_persona(self, nombre):
        """Añade una persona sin amigos. O(1) esperado."""
        if nombre in self._indice:
            raise ValueError(f"persona repetida: {nombre}")
        self._indice[nombre] = len(self._nombres)
        self._nombres.append(nombre)
        self._ady.append([])

    def _id(self, nombre):
        """Nombre -> número. ValueError si la persona no existe. O(1) esperado."""
        try:
            return self._indice[nombre]
        except KeyError:
            raise ValueError(f"persona desconocida: {nombre}") from None

    def num_personas(self):
        return len(self._nombres)

    def num_amistades(self):
        return self._m

    def personas(self):
        return list(self._nombres)

    def amigos(self, nombre):
        """Amigos de `nombre`, en el orden en que se añadieron. O(grado)."""
        return [self._nombres[v] for v in self._ady[self._id(nombre)]]

    def grado(self, nombre):
        return len(self._ady[self._id(nombre)])

    def son_amigos(self, a, b):
        """¿Hay amistad entre a y b? Recorre la lista de a: O(grado(a))."""
        return self._id(b) in self._ady[self._id(a)]

    # ------------------------------------------------------------ Ejercicio 1
    # Define la inserción de una amistad no dirigida entre las personas a y b.
    def anadir_amistad(self, a, b):
        """Añade la amistad {a, b}.

        Contrato:
          - a o b desconocidos      -> ValueError (lo hace self._id)
          - a == b                  -> ValueError (no hay lazos)
          - la amistad ya existía   -> no cambia nada y devuelve False
          - si no                   -> la añade EN LAS DOS LISTAS, m += 1, devuelve True
        Coste: O(grado(a)) por la comprobación de duplicado.
        """
        # Tiempo: O(1+grado(a)) esperado/amortizado; memoria adicional O(1), dos referencias nuevas.
        # grado(a) es el número de amigos de a; traducción de nombres O(1) esperada y append amortizado.
        # Traduce el nombre de a a su número interno y falla si la persona no existe.
        numero_a = self._id(a)
        # Traduce el nombre de b a su número interno y falla si la persona no existe.
        numero_b = self._id(b)
        
        # Comprueba si los dos nombres corresponden a la misma persona.
        if a == b:
            # Rechaza la amistad consigo misma porque el grafo no admite lazos.
            raise ValueError("No hay lazos")
        
        # Comprueba si b ya está en la lista de amigos de a.
        if numero_b in self._ady[numero_a]:
            # Devuelve False sin modificar nada cuando esa amistad ya existía.
            return False
            
        # Añade a b a la lista de amigos de a.
        self._ady[numero_a].append(numero_b)
        # Añade a a a la lista de amigos de b para conservar la amistad en ambos sentidos.
        self._ady[numero_b].append(numero_a)
        
        # Cuenta una sola amistad nueva, aunque se hayan añadido dos entradas de adyacencia.
        self._m += 1
        # Devuelve True para indicar que la amistad sí se ha incorporado.
        return True
        

    # Define la consulta de los amigos compartidos conservando el orden de la lista de a.
    def amigos_en_comun(self, a, b):
        """Amigos de a que también lo son de b, en el orden de la lista de a.

        Pista: pasa los amigos de b a un set y recorre los de a.
        Coste: O(grado(a) + grado(b)) esperado. Nada de dos bucles anidados.
        """
        # Tiempo: O(grado(a)+grado(b)) esperado.
        # Memoria adicional: O(grado(b)), incluida la salida.
        # Usa solo el conjunto de amigos de b; el resultado tiene como máximo grado(b) nombres. Hash O(1) esperado.
        
        # Crea un conjunto con los números de los amigos de b para consultar pertenencia rápidamente.
        conjunto_amigos_b = set(self._ady[self._id(b)])
        
        # Crea la lista en la que se devolverán los nombres compartidos.
        resultado = []
        
        # Recorre los números de los amigos de a en el orden de su lista de adyacencia.
        for amigo in self._ady[self._id(a)]:
            # Comprueba si ese amigo de a también aparece entre los amigos de b.
            if amigo in conjunto_amigos_b:
                # Traduce el número del amigo compartido a su nombre y lo añade al resultado.
                resultado.append(self._nombres[amigo])
            
        # Devuelve los nombres comunes en el mismo orden en que aparecían entre los amigos de a.
        return resultado

    # ------------------------------------------------------------ Ejercicio 2
    # Define la asignación de una etiqueta de componente conexa a cada persona.
    def etiquetas_de_grupo(self):
        """Lista `grupo` de longitud n: grupo[i] = número del grupo de la persona i.

        Un grupo es una componente conexa. Los grupos se numeran 0, 1, 2...
        en el orden en que aparece su primera persona (la de menor número):
        recorre las personas 0..n-1 y lanza un recorrido desde cada una que
        siga sin grupo.

        OBLIGATORIO: con una PILA explícita (una lista con append/pop), sin
        recursión. Hay un test con una cadena de 100 000 personas.
        Coste: O(n + m).
        """
        # Tiempo: O(n+self._m) esperado; memoria adicional O(n), incluidas etiquetas y pila.
        # n ya se calcula como len(self._nombres); self._m cuenta las amistades una sola vez.
        # Los accesos _id al diccionario cuestan O(1) esperado.
        
        # Obtiene el número de personas para reservar una etiqueta por vértice.
        n = len(self._nombres)
        # Crea las etiquetas con -1 para indicar que ninguna persona tiene todavía grupo.
        lista_grupos = n* [-1]
        
        # Empieza a numerar los grupos por el número 0.
        grupo = 0
        
        # Recorre los nombres de las personas en su orden de registro.
        for nombre_amigo in self._nombres:
            # Obtiene el número interno de la persona que se está considerando.
            id_amigo = self._id(nombre_amigo)
            # Comprueba si un recorrido anterior ya asignó un grupo a esa persona.
            if lista_grupos[id_amigo] != -1:
                # La omite para no volver a recorrer una componente ya etiquetada.
                continue
            
            # Crea la pila de personas pendientes de explorar en esta nueva componente.
            pila = []
            # Añade a la pila la primera persona encontrada sin grupo.
            pila.append(id_amigo)
            
            # Continúa mientras queden personas pendientes en esta componente.
            while (pila != []):
                # Lee la persona situada en lo alto de la pila.
                persona_a_comprobar = pila[-1]
                # Le asigna la etiqueta del grupo que se está recorriendo.
                lista_grupos[persona_a_comprobar] = grupo
                # Retira de la pila a la persona que se va a explorar ahora.
                pila.pop()
                
                # Recorre los números de todos sus amigos.
                for vecino in self._ady[persona_a_comprobar]:
                    # Comprueba si ese vecino ya tiene algún grupo asignado.
                    if lista_grupos[vecino] != -1:
                        # Omite los vecinos ya marcados para evitar ciclos y entradas repetidas.
                        continue
                    
                    # Marca al vecino con el grupo antes de añadirlo a la pila.
                    lista_grupos[vecino] = grupo
                    
                    # Guarda ese vecino como pendiente de explorar posteriormente.
                    pila.append(vecino)
            
            # Tras agotar la pila, reserva el siguiente número para otra componente desconectada.
            grupo += 1
        
        # Devuelve una etiqueta de grupo para cada persona, usando sus números internos como índices.
        return lista_grupos
                
                

    def grupos(self):
        """Lista de grupos; cada grupo, la lista de sus nombres por número. O(n + m)."""
        grupo = self.etiquetas_de_grupo()
        salida = [[] for _ in range(max(grupo) + 1)] if grupo else []
        for i, g in enumerate(grupo):
            salida[g].append(self._nombres[i])
        return salida

    def mismo_grupo(self, a, b):
        """¿Hay alguna cadena de amistades entre a y b? O(n + m)."""
        u, v = self._id(a), self._id(b)
        grupo = self.etiquetas_de_grupo()
        return grupo[u] == grupo[v]

    # ------------------------------------------------------------ Ejercicio 3
    # Define el BFS desde el número interno origen para calcular distancias mínimas en amistades y padres.
    def _bfs(self, origen: int):
        """BFS desde el número `origen`. Devuelve (dist, padre), dos listas de longitud n.

        dist[v]  = mínimo número de amistades para llegar de origen a v (-1 si no se llega)
        padre[v] = persona desde la que se descubrió v (-1 para el origen y los no alcanzados)

        Reglas: los vecinos se exploran en el orden de self._ady[u]; la cola es
        un collections.deque (popleft es O(1); list.pop(0) es O(n)); y se marca
        al METER en la cola. Coste: O(n + m).
        """
        # Coste pedido: tiempo O(n+self._m); memoria adicional O(n), incluidas dist, padre y cola.
        # n ya se calcula como len(self._nombres); self._m cuenta las amistades una sola vez.
        
        
        # Obtiene el número de personas de la red.
        n = len(self._nombres)
        
        # Inicializa las distancias a -1 para indicar que aún no se ha descubierto a ninguna persona.
        distancia = n*[-1]
        # Inicializa los padres a -1 para indicar que todavía no existe un predecesor conocido.
        padre = n*[-1]    

        # Crea una cola FIFO para explorar las personas por niveles de distancia.
        cola = deque()
        # Mete al origen como primera persona pendiente de explorar.
        cola.append(origen)
        # Marca el origen con distancia cero para no redescubrirlo en un ciclo.
        distancia[origen] = 0
            
        # Continúa mientras queden personas pendientes en la cola.
        while cola:
            # Lee la persona que lleva más tiempo esperando en la cola.
            persona_a_comprobar = cola[0]
            # La retira del frente antes de explorar sus vecinos.
            cola.popleft()
            # Recorre sus amigos en el orden de la lista de adyacencia.
            for vecino in self._ady[persona_a_comprobar]:
                # Comprueba si ese vecino ya fue descubierto o es el propio origen.
                if distancia[vecino] != -1 or vecino == origen:
                    # Omite esos casos para no añadir otra vez una persona ya marcada.
                    continue
                
                # Asigna al vecino una amistad más que la distancia de la persona desde la que se llega.
                distancia[vecino] = distancia[persona_a_comprobar] +1
                # Añade al vecino al final de la cola para explorar más adelante sus propios amigos.
                cola.append(vecino)
                # Recuerda desde qué persona se descubrió al vecino para poder reconstruir un camino.
                padre[vecino] = persona_a_comprobar
                    
        # Devuelve las listas de distancias mínimas y de padres del recorrido.
        return distancia, padre
        
        

    def separacion(self, a, b):
        """Grados de separación entre a y b: amistades del camino más corto, -1 si no hay."""
        u, v = self._id(a), self._id(b)
        dist, _ = self._bfs(u)
        return dist[v]

    def niveles(self, nombre):
        """Personas agrupadas por distancia a `nombre`: [[nombre], [amigos], [amigos de amigos], ...]."""
        dist, _ = self._bfs(self._id(nombre))
        alcanzadas = [d for d in dist if d != -1]
        salida = [[] for _ in range(max(alcanzadas) + 1)]
        for i, d in enumerate(dist):
            if d != -1:
                salida[d].append(self._nombres[i])
        return salida

    # Define la obtención de una cadena de presentaciones mínima entre los nombres a y b.
    def cadena(self, a: str, b: str):
        """Cadena de presentaciones más corta de a a b: [a, ..., b].

        [a] si a == b; [] si no están conectados. Usa _bfs y sigue `padre`
        hacia atrás desde b; luego dale la vuelta. Coste: O(n + m).
        """
        # Tiempo: O(len(self._nombres)+self._m) esperado; memoria adicional O(len(self._nombres)).
        # self._nombres contiene las personas; self._m cuenta las amistades. Incluye BFS y cadena resultado.
        # Si a == b, el retorno anticipado cuesta O(1); las traducciones _id cuestan O(1) esperado.
        
        # Comprueba si origen y destino son el mismo nombre.
        if (a == b):
            # Devuelve una cadena de una sola persona porque no hace falta recorrer ninguna amistad.
            return [a]
        
        # Traduce el nombre de origen a su número interno.
        num_a = self._id(a)
        # Traduce el nombre de destino a su número interno.
        num_b = self._id(b)
        # Ejecuta BFS desde el origen para calcular las distancias mínimas y los padres.
        distancia_bfs, padres_bfs = self._bfs(num_a)
        
        # Comprueba si el destino sigue sin distancia porque no es alcanzable desde el origen.
        if distancia_bfs[num_b] == -1:
            # Devuelve una lista vacía al no existir ninguna cadena entre las dos personas.
            return []
        
        # Empieza a reconstruir la cadena por el destino b.
        cadena_final = [b]
        
        # Sigue retrocediendo mientras la última persona añadida tenga un padre en el árbol BFS.
        while (padres_bfs[self._id(cadena_final[-1])] != -1):
            # Obtiene el número del padre de la persona que está al final de la cadena reconstruida.
            num_padre = padres_bfs[self._id(cadena_final[-1])]
            # Traduce ese número de padre a su nombre.
            padre = self._nombres[num_padre]
            # Añade ese nombre al final: la cadena se está formando del destino hacia el origen.
            cadena_final.append(padre)
        
        
        
        # Invierte la cadena y crea una lista para presentarla desde a hasta b.
        cadena_final = list(reversed(cadena_final))
        # Devuelve la cadena mínima de nombres en el orden de presentación.
        return cadena_final
        
        
        

    # -------------------------------------------------------- Ejercicio extra
    def sugerencias(self, nombre):
        """'Personas que quizá conozcas'.

        Candidatos: amigos de amigos de `nombre` que no son ella misma ni ya
        amigos suyos. Para cada uno, cuántos amigos tiene en común con `nombre`.
        Devuelve una lista de pares (candidato, comunes) ordenada por comunes
        de mayor a menor y, a igualdad, por número de persona (de menor a mayor).

        Pistas: un set con los amigos de `nombre` y un diccionario contador
        candidato -> comunes (como las frecuencias de la práctica 08). No hace
        falta un BFS completo: basta con dos niveles de bucles sobre listas.
        Coste: O(suma de los grados de sus amigos + S log S), S = candidatos.
        """
        # Extra: tiempo esperado O(Σ grado(amigo)+s log(s+1)); memoria O(grado(nombre)+s) (no corresponde con esta implementación).
        # La suma recorre los amigos de nombre; s = número de candidatos distintos.
        # Incluye conjunto, contador y salida; coste del método propuesto en el README. Pendiente.
        # TODO: implementar
        raise NotImplementedError("Ejercicio extra: sugerencias")


# ---------------------------------------------------------------- la red de ejemplo
PERSONAS_EJEMPLO = ["Ana", "Bruno", "Carla", "David", "Elena", "Fede",
                    "Gloria", "Hugo", "Irene", "Jorge", "Lucas"]

AMISTADES_EJEMPLO = [
    ("Ana", "Bruno"), ("Ana", "Carla"), ("Bruno", "Carla"), ("Bruno", "David"),
    ("Carla", "David"), ("Carla", "Elena"), ("David", "Fede"), ("Elena", "Fede"),
    ("Fede", "Gloria"), ("Hugo", "Irene"), ("Irene", "Jorge"),
]


def red_de_ejemplo():
    return RedSocial(PERSONAS_EJEMPLO, AMISTADES_EJEMPLO)
