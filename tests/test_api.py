def make_product(client, name="Тышқан", price=5000, stock=10):
    r = client.post("/products", json={"name": name, "price": price, "stock": stock})
    assert r.status_code == 201
    return r.get_json()["id"]


def test_health_ok(client):
    r = client.get("/health")
    assert r.status_code == 200
    assert r.get_json()["db"] == "up"


def test_create_and_search_product(client):
    make_product(client, "Пернетақта", 12000, 5)
    make_product(client, "Монитор", 90000, 2)
    r = client.get("/products?q=перне")
    assert r.status_code == 200
    data = r.get_json()
    assert len(data) == 1 and data[0]["name"] == "Пернетақта"


def test_invalid_product_rejected(client):
    r = client.post("/products", json={"name": "", "price": -1})
    assert r.status_code == 400


def test_cart_total(client):
    a = make_product(client, "A", 100, 10)
    b = make_product(client, "B", 250.5, 10)
    client.post("/cart/ali/items", json={"product_id": a, "qty": 2})
    client.post("/cart/ali/items", json={"product_id": b, "qty": 1})
    client.post("/cart/ali/items", json={"product_id": a, "qty": 1})
    cart = client.get("/cart/ali").get_json()
    assert cart["total"] == 550.5
    assert cart["items"][0]["qty"] == 3


def test_order_success_reduces_stock(client):
    pid = make_product(client, "Ноутбук", 350000, 3)
    client.post("/cart/ali/items", json={"product_id": pid, "qty": 2})
    r = client.post("/orders", json={"user": "ali"})
    assert r.status_code == 201
    assert r.get_json()["total"] == 700000
    assert client.get(f"/products/{pid}").get_json()["stock"] == 1
    assert client.get("/cart/ali").get_json()["items"] == []
    oid = r.get_json()["order_id"]
    assert client.get(f"/orders/{oid}").get_json()["items"][0]["qty"] == 2


def test_order_insufficient_stock(client):
    pid = make_product(client, "Редкий", 100, 1)
    client.post("/cart/ali/items", json={"product_id": pid, "qty": 5})
    r = client.post("/orders", json={"user": "ali"})
    assert r.status_code == 409
    assert client.get(f"/products/{pid}").get_json()["stock"] == 1


def test_order_empty_cart(client):
    r = client.post("/orders", json={"user": "nobody"})
    assert r.status_code == 400


def test_unknown_product_404(client):
    assert client.get("/products/99999").status_code == 404
