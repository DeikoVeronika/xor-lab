<h1>
Розподілене XOR-шифрування на Google Cloud Platform (PARCS)
</h1>

Цей репозиторій лабораторної роботи, присвяченої розгортанню розподіленої обчислювальної системи PARCS у хмарному середовищі Google Cloud Platform (GCP) та реалізації паралельного алгоритму XOR-шифрування файлів.

<h2>
  📌 Постановка задачі
</h2>

Мета роботи: Отримати навички роботи з хмарними обчисленнями, налаштування кластера (Master + Workers) та розробки паралельних алгоритмів.

Основні завдання:

1. Обрати платформу PARCS (Python).

2. Розгорнути систему (Master + Workers) у Google Cloud.

3. Реалізувати алгоритм XOR-шифрування.

4. Провести тестування продуктивності (Speedup & Efficiency).

5. Проаналізувати результати масштабування.

<h2>🔐 Алгоритм XOR-шифрування</h2>

XOR-шифрування (шифр Вернама) — це симетричний алгоритм, що базується на побітовій операції "виключне АБО".

Принцип роботи

Шифрування виконується шляхом операції XOR між бітами відкритого тексту ($P$) і бітами ключа ($K$).

Формули:

Шифрування: $C = P \oplus K$

Дешифрування: $P = C \oplus K$

Де:

$C$ — зашифроване повідомлення.

$P$ — початкове повідомлення.

$K$ — секретний ключ.

$\oplus$ — операція XOR (повертає 1, якщо біти різні, і 0, якщо однакові).

Приклад:

<pre><code>'A' (01000001) 'p' (01110000)

XOR  00110001</code></pre>

Особливість: Застосування алгоритму двічі з тим самим ключем повертає початкові дані.

<h2>
  🚀 Хід роботи та Налаштування (Deployment)
</h2>

Для виконання роботи використовувався Google Cloud CLI та Docker-образ hummer12007/parcs-node.

Етап 1: Налаштування середовища

Встановлення та ініціалізація Google Cloud SDK:

<pre><code># Ініціалізація конфігурації
gcloud init

# Створення нового проєкту та вибір його як активного

gcloud config set project parcs-xor-new</code></pre>

Етап 2: Підготовка мережі

Необхідно відкрити порти для комунікації між нодами (Pyro4 потребує відкритого доступу).

<pre><code># Активація Compute Engine API
gcloud services enable compute.googleapis.com

# Налаштування регіону

gcloud config set compute/zone europe-north1-a
gcloud config set compute/region europe-north1

# Відкриття всіх TCP портів (для внутрішньої комунікації та доступу до Master)

gcloud compute firewall-rules create allow-all --action ALLOW --rules tcp:1-65535 --source-ranges 0.0.0.0/0</code></pre>

Етап 3: Створення віртуальних машин

Кластер складається з однієї Master-ноди та трьох Worker-нод.

1. Запуск Master-ноди:

<pre><code>gcloud compute instances create-with-container master

--container-image=registry.hub.docker.com/hummer12007/parcs-node

--container-env PARCS_ARGS="master"</code></pre>

2. Отримання IP-адреси Master-ноди:

<pre><code>gcloud compute instances describe master --format="get(networkInterfaces[0].networkIP)"

# Приклад отриманого IP: 10.166.0.2</code></pre>

3. Запуск Worker-нод:
Воркерам передається IP-адреса майстра для автоматичного підключення.

<pre><code>gcloud compute instances create-with-container worker1 worker2 worker3

--container-image=registry.hub.docker.com/hummer12007/parcs-node

--container-env=PARCS_ARGS="worker 10.166.0.2"</code></pre>

Етап 4: Налаштування Master-контейнера

Для доступу до системи (NetInfo, запуск задач) з локального комп'ютера потрібно прокинути порт 8080.

<pre><code># Підключення по SSH
gcloud compute ssh master

# Перезапуск контейнера з відкритим портом

# 1. Зупинка старих контейнерів

docker stop $(docker ps -q)
docker rm $(docker ps -aq)

# 2. Запуск нового master-контейнера

docker run -d -p 8080:8080 --name parcs-master -e PARCS_ARGS="master"

registry.hub.docker.com/hummer12007/parcs-node</code></pre>

<h2>
  📊 Результати тестування
</h2>

Тестування проводилося на файлах розміром 50 МБ та 100 МБ.
Задача: розподілити файл на частини, зашифрувати на воркерах, зібрати результат.

Показники продуктивності (файл 100 МБ)

<table>
<thead>
<tr>
<th>Кількість воркерів</th>
<th>Час виконання (сек)</th>
<th>Прискорення S(p)</th>
<th>Ефективність E(p)</th>
</tr>
</thead>
<tbody>
<tr>
<td><strong>1</strong></td>
<td>83 с</td>
<td>1.00</td>
<td>1.00</td>
</tr>
<tr>
<td><strong>2</strong></td>
<td>82 с</td>
<td>1.01</td>
<td>0.50</td>
</tr>
<tr>
<td><strong>3</strong></td>
<td>81 с</td>
<td>1.02</td>
<td>0.34</td>
</tr>
</tbody>
</table>

Формули:

Прискорення: $S(p) = T_1 / T_p$

Ефективність: $E(p) = S(p) / p$

<h2>
  📉 Аналіз результатів
</h2>

Як видно з таблиці, час виконання на 1, 2 та 3 воркерах залишився майже однаковим (83с vs 81с).

Висновки:

Збільшення кількості воркерів не дало реального прискорення (максимум 1.02×).

Ефективність системи різко впала (до 34% на 3-х воркерах).

Причина: Операція XOR є дуже швидкою та "легкою" обчислювально. Накладні витрати (Overhead) на передачу великих обсягів даних мережею, серіалізацію та роботу Pyro4 значно перевищують час, зекономлений на паралельному обчисленні.

Для таких задач ("lightweight computation, heavy I/O") використання розподілених систем типу PARCS є менш доцільним без оптимізації передачі даних.
