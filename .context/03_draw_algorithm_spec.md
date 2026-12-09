# Secret Santa Draw Algorithm Specification (`groups/services/draw_service.py`)

## 1. Objetivo del Algoritmo
Generar un emparejamiento válido (*Derangement* o permutación sin puntos fijos) donde cada participante aprobado $u \in U$ regale exactamente a un participante y reciba exactamente de uno, cumpliendo todas las restricciones.

## 2. Reglas de Validación Previas al Sorteo
- El grupo debe estar en estado `OPEN` y ser de tipo `SECRET_SANTA`.
- Debe haber un mínimo de **3 participantes** con estado `APPROVED`.
- Si hay exactamente 2 participantes, el sorteo es trivial pero carece de misterio; el sistema debe exigir mínimo 3 para `SECRET_SANTA`.

## 3. Enfoque Algorítmico: Ciclo Hamiltoniano Aleatorio + Backtracking con Exclusiones

### Caso A: Sin reglas de exclusión (`ExclusionRule` vacío)
Para evitar sub-ciclos cerrados de 2 personas (donde A le regala a B y B le regala a A, arruinando la sorpresa en grupos pequeños):
1. Obtener la lista de IDs de usuarios aprobados: `users = list(approved_users)`.
2. Mezclar la lista aleatoriamente usando ` secrets.SystemRandom().shuffle(users)` (usar módulo criptográfico `secrets` de Python, no `random` básico).
3. Formar un único ciclo cerrado: el usuario en el índice `i` le regala al usuario en el índice `(i + 1) % len(users)`.
4. **Ventaja:** Complejidad $O(N)$, garantiza matemáticamente cero auto-asignaciones ($A \neq A$), cero bucles recíprocos ($A \leftrightarrow B$) si $N \ge 3$, y todos quedan conectados en una sola cadena.

### Caso B: Con reglas de exclusión (Ej. parejas que no quieren salir juntas)
1. Construir un grafo dirigido donde los nodos son los participantes y las aristas válidas $(u, v)$ existen si $u \neq v$ y $(u, v) \notin \text{ExclusionRules}$, además de evitar recíprocos directos si $N \ge 4$.
2. Utilizar un algoritmo de **Backtracking con heurística MRV (Minimum Remaining Values)**: ordenar primero a los participantes que tienen más restricciones de exclusión.
3. En cada paso, barajar los candidatos válidos con `secrets.SystemRandom().shuffle()`.
4. Si el backtracking no encuentra solución (ej. alguien fue excluido de regalarle a todos los demás), lanzar una excepción controlada `ImpossibleDrawException` con un mensaje claro para el Admin: *"Las reglas de exclusión configuradas hacen matemáticamente imposible el sorteo. Por favor, relaja alguna restricción."*

## 4. Persistencia Atómica
- Todo el proceso corre dentro de `with transaction.atomic():`.
- Se bloquea la fila del grupo con `ExchangeGroup.objects.select_for_update().get(id=group_id)` para evitar doble clic concurrente del Admin.
- Se insertan los resultados masivamente usando `SecretSantaMatch.objects.bulk_create(matches)`.
- Se actualiza `group.status = 'DRAWN'` y se guarda.