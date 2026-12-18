# Normalización — Adixon Productos (3NF)

## 1FN — Primera Forma Normal

Todos los atributos son atómicos: ningún campo almacena listas ni valores
múltiples. El caso que más lo ilustra es la relación entre pedidos y
productos: un pedido con varios productos **no** se guarda como una lista
dentro de `orders` (ej. `product_ids: [12, 45, 8]`), sino como filas
separadas en `order_items`, una por cada producto del pedido. Tampoco hay
grupos repetidos (no existen columnas tipo `producto_1`, `producto_2`,
`producto_3` en `orders`).

## 2FN — Segunda Forma Normal

Exige que no haya dependencias parciales: todo atributo no-clave debe
depender de la clave primaria **completa**, no solo de una parte. Esto
solo es relevante en tablas con clave compuesta. En este modelo, todas
las tablas usan una clave primaria simple (`id` autogenerado), incluida
`order_items` — aunque conceptualmente su identidad real es la pareja
(`order_id`, `product_id`), se usó un `id` propio en vez de una clave
compuesta. Como no hay claves compuestas en ninguna tabla, no puede haber
dependencias parciales, y 2FN se cumple automáticamente en todo el
modelo.

## 3FN — Tercera Forma Normal

Exige que no haya dependencias transitivas: ningún atributo no-clave
puede depender de otro atributo no-clave en vez de depender directamente
de la clave primaria. Tres decisiones de diseño concretas:

**`unit_price` en `order_items`, no en `products.price`.** El precio de
un producto cambia con el tiempo. Si `order_items` leyera el precio
directamente de `products`, el importe de un pedido antiguo cambiaría
retroactivamente cada vez que el producto subiera o bajara de precio.
Por eso se "congela" el precio del momento de la compra como su propio
atributo, dependiente únicamente de la línea de pedido.

**`country` directo en `customers`, sin tabla `countries` aparte.**
`country` es un atributo atómico que depende directamente de la clave
primaria (`customer_id`) — cada cliente tiene un único país. No hay
ninguna dependencia transitiva que resolver: separar `country` en su
propia tabla solo tendría sentido si necesitáramos atributos adicionales
del país en sí (moneda, impuestos), que no es el caso aquí.

**`customer_name` NO se almacena en `orders`.** Solo se guarda
`customer_id` (FK), y el nombre se obtiene mediante `JOIN` con
`customers`. Si `orders` guardara también `customer_name`, ese atributo
dependería de `customer_id` (otro atributo no-clave de `orders`), no de
la clave primaria `order_id` — una dependencia transitiva clásica, y
además generaría datos obsoletos si el cliente cambia su nombre, y
ambigüedad si dos clientes distintos comparten nombre.

## Relación orders ↔ products: tabla intermedia

Un pedido puede incluir varios productos, y un mismo producto puede
aparecer en muchos pedidos distintos: es una relación **muchos a
muchos (M:N)**. Un modelo relacional no puede representar M:N con una
FK directa en ninguna de las dos tablas (no caben varios `product_id` en
una sola fila de `orders`). Se resuelve con la tabla intermedia
`order_items`, que descompone la M:N en dos relaciones 1:N:
`orders` 1→N `order_items`, y `products` 1→N `order_items`. Cada fila de
`order_items` representa "un producto concreto dentro de un pedido
concreto", con sus propios atributos (`quantity`, `unit_price`,
`discount`) que solo tienen sentido para esa combinación específica.

## Otra dependencia resuelta con tabla intermedia: reviews

Por el mismo motivo, `reviews` no se relaciona directamente con
`products` ni con `customers` (evitando duplicar `customer_id` y
`product_id`, ambos derivables), sino con `order_items` mediante
`order_item_id`. Esto además impone una regla de negocio de forma
natural: solo puede existir una valoración de un producto si existe una
línea de pedido real que lo respalde — es decir, solo puede opinar quien
realmente lo compró.