from flask import Flask, render_template, request, redirect, url_for, flash
from datetime import datetime
import banco

app = Flask(__name__)
app.secret_key = "chave_segura_taskin"

# Cria o banco de dados na primeira execução
banco.criar_banco()


@app.route("/")
def index():
    conn = banco.get_connection()
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*) FROM clientes")
    total_clientes = cur.fetchone()[0]

    cur.execute("SELECT COUNT(*) FROM servicos")
    total_servicos = cur.fetchone()[0]

    cur.execute("""
        SELECT COUNT(*) FROM ordens 
        WHERE status_ordem IS NULL OR status_ordem = '' OR status_ordem = 'aberta'
    """)
    ordens_abertas = cur.fetchone()[0]

    conn.close()

    return render_template(
        "index.html",
        total_clientes=total_clientes,
        total_servicos=total_servicos,
        ordens_abertas=ordens_abertas
    )


# -------------------------
# CLIENTES
@app.route("/clientes")
def listar_clientes():
    conn = banco.get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM clientes ORDER BY nome_cliente")
    clientes = cur.fetchall()
    conn.close()
    return render_template("clientes.html", clientes=clientes)


@app.route("/clientes/novo", methods=["GET", "POST"])
def novo_cliente():
    if request.method == "POST":
        nome = request.form.get("nome_cliente")
        telefone = request.form.get("telefone_cliente")
        email = request.form.get("email_cliente")
        cpf = request.form.get("cpf_cliente")
        genero = request.form.get("genero_cliente")
        datanas = request.form.get("datanas_cliente") or None

        conn = banco.get_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO clientes (nome_cliente, telefone_cliente, email_cliente, cpf_cliente, genero_cliente, datanas_cliente)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (nome, telefone, email, cpf, genero, datanas))
        conn.commit()
        conn.close()
        flash("Cliente cadastrado com sucesso!", "success")
        return redirect(url_for("listar_clientes"))

    return render_template("client_form.html")


@app.route("/clientes/editar/<int:id_cliente>", methods=["GET", "POST"])
def editar_cliente(id_cliente):
    conn = banco.get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM clientes WHERE id_cliente = ?", (id_cliente,))
    cliente = cur.fetchone()

    if not cliente:
        conn.close()
        flash("Cliente não encontrado.", "danger")
        return redirect(url_for("listar_clientes"))

    if request.method == "POST":
        nome = request.form.get("nome_cliente")
        telefone = request.form.get("telefone_cliente")
        email = request.form.get("email_cliente")
        cpf = request.form.get("cpf_cliente")
        genero = request.form.get("genero_cliente")
        datanas = request.form.get("datanas_cliente") or None

        cur.execute("""
            UPDATE clientes
            SET nome_cliente = ?, telefone_cliente = ?, email_cliente = ?, cpf_cliente = ?, genero_cliente = ?, datanas_cliente = ?
            WHERE id_cliente = ?
        """, (nome, telefone, email, cpf, genero, datanas, id_cliente))

        conn.commit()
        conn.close()
        flash("Cliente atualizado com sucesso!", "success")
        return redirect(url_for("listar_clientes"))

    conn.close()
    return render_template("client_form.html", cliente=cliente)


@app.route("/clientes/delete/<int:id_cliente>", methods=["POST"])
def delete_cliente(id_cliente):
    conn = banco.get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM clientes WHERE id_cliente = ?", (id_cliente,))
    conn.commit()
    conn.close()
    flash("Cliente removido com sucesso!", "info")
    return redirect(url_for("listar_clientes"))


# -------------------------
# SERVIÇOS
@app.route("/servicos")
def listar_servicos():
    conn = banco.get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM servicos ORDER BY nome_servico")
    servicos = cur.fetchall()
    conn.close()
    return render_template("services.html", servicos=servicos)


@app.route("/servicos/novo", methods=["GET", "POST"])
def novo_servico():
    if request.method == "POST":
        nome = request.form.get("nome_servico")
        descricao = request.form.get("descricao_servico")
        preco = request.form.get("preco_servico") or None

        try:
            preco = float(preco) if preco else None
        except ValueError:
            preco = None

        conn = banco.get_connection()
        cur = conn.cursor()
        cur.execute("""
            INSERT INTO servicos (nome_servico, descricao_servico, preco_servico)
            VALUES (?, ?, ?)
        """, (nome, descricao, preco))
        conn.commit()
        conn.close()
        flash("Serviço cadastrado com sucesso!", "success")
        return redirect(url_for("listar_servicos"))

    return render_template("service_form.html")


@app.route("/servicos/editar/<int:id_servico>", methods=["GET", "POST"])
def editar_servico(id_servico):
    conn = banco.get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM servicos WHERE id_servico = ?", (id_servico,))
    servico = cur.fetchone()

    if not servico:
        conn.close()
        flash("Serviço não encontrado.", "danger")
        return redirect(url_for("listar_servicos"))

    if request.method == "POST":
        nome = request.form.get("nome_servico")
        descricao = request.form.get("descricao_servico")
        preco = request.form.get("preco_servico") or None

        try:
            preco = float(preco) if preco else None
        except ValueError:
            preco = None

        cur.execute("""
            UPDATE servicos
            SET nome_servico = ?, descricao_servico = ?, preco_servico = ?
            WHERE id_servico = ?
        """, (nome, descricao, preco, id_servico))
        conn.commit()
        conn.close()
        flash("Serviço atualizado com sucesso!", "success")
        return redirect(url_for("listar_servicos"))

    conn.close()
    return render_template("service_form.html", servico=servico)


@app.route("/servicos/delete/<int:id_servico>", methods=["POST"])
def delete_servico(id_servico):
    conn = banco.get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM servicos WHERE id_servico = ?", (id_servico,))
    conn.commit()
    conn.close()
    flash("Serviço removido com sucesso!", "info")
    return redirect(url_for("listar_servicos"))


# -------------------------
# ORDENS
@app.route("/ordens")
def listar_ordens():
    status = request.args.get("status")
    conn = banco.get_connection()
    cur = conn.cursor()

    if status:
        cur.execute("""
            SELECT o.*, c.nome_cliente, s.nome_servico
            FROM ordens o
            JOIN clientes c ON o.id_cliente=c.id_cliente
            JOIN servicos s ON o.id_servico=s.id_servico
            WHERE o.status_ordem = ?
            ORDER BY o.data_abertura DESC
        """, (status,))
    else:
        cur.execute("""
            SELECT o.*, c.nome_cliente, s.nome_servico
            FROM ordens o
            JOIN clientes c ON o.id_cliente=c.id_cliente
            JOIN servicos s ON o.id_servico=s.id_servico
            ORDER BY o.data_abertura DESC
        """)

    ordens = cur.fetchall()
    conn.close()
    return render_template("orders.html", ordens=ordens, filtro=status)


@app.route("/ordens/nova", methods=["GET", "POST"])
def nova_ordem():
    conn = banco.get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id_cliente, nome_cliente FROM clientes ORDER BY nome_cliente")
    clientes = cur.fetchall()
    cur.execute("SELECT id_servico, nome_servico FROM servicos ORDER BY nome_servico")
    servicos = cur.fetchall()

    if request.method == "POST":
        id_cliente = request.form.get("id_cliente")
        id_servico = request.form.get("id_servico")
        data_abertura = request.form.get("data_abertura") or datetime.now().strftime("%Y-%m-%d")
        status = request.form.get("status_ordem") or "aberta"

        cur.execute("""
            INSERT INTO ordens (id_cliente, id_servico, status_ordem, data_abertura)
            VALUES (?, ?, ?, ?)
        """, (id_cliente, id_servico, status, data_abertura))
        conn.commit()
        conn.close()
        flash("Ordem criada com sucesso!", "success")
        return redirect(url_for("listar_ordens"))

    conn.close()
    return render_template("order_form.html", clientes=clientes, servicos=servicos)


@app.route("/ordens/<int:id_ordem>")
def detalhes_ordem(id_ordem):
    conn = banco.get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT o.*, c.nome_cliente, s.nome_servico
        FROM ordens o
        JOIN clientes c ON o.id_cliente=c.id_cliente
        JOIN servicos s ON o.id_servico=s.id_servico
        WHERE o.id_ordem = ?
    """, (id_ordem,))
    ordem = cur.fetchone()
    conn.close()
    return render_template("order_detail.html", ordem=ordem)


@app.route("/ordens/atualizar/<int:id_ordem>", methods=["POST"])
def atualizar_ordem(id_ordem):
    status = request.form.get("status_ordem")
    conn = banco.get_connection()
    cur = conn.cursor()
    cur.execute("""
        UPDATE ordens
        SET status_ordem = ?, 
            data_fechamento = CASE WHEN ? = 'finalizada' THEN DATE('now') ELSE data_fechamento END
        WHERE id_ordem = ?
    """, (status, status, id_ordem))
    conn.commit()
    conn.close()
    flash("Status atualizado com sucesso!", "success")
    return redirect(url_for("listar_ordens"))


@app.route("/ordens/delete/<int:id_ordem>", methods=["POST"])
def delete_ordem(id_ordem):
    conn = banco.get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM ordens WHERE id_ordem = ?", (id_ordem,))
    conn.commit()
    conn.close()
    flash("Ordem removida com sucesso!", "info")
    return redirect(url_for("listar_ordens"))


# -------------------------
# FEEDBACK / SOBRE
@app.route("/feedback", methods=["GET", "POST"])
def feedback():
    if request.method == "POST":
        nome = request.form.get("nome_adm_feedback")
        avaliacao = request.form.get("avaliacao_adm")
        conn = banco.get_connection()
        cur = conn.cursor()
        cur.execute("INSERT INTO feedbacks (nome_adm_feedback, avaliacao_adm) VALUES (?, ?)", (nome, avaliacao))
        conn.commit()
        conn.close()
        flash("Feedback enviado com sucesso!", "success")
        return redirect(url_for("index"))
    return render_template("sobre.html")


@app.route("/sobre")
def sobre():
    return render_template("sobre.html")


if __name__ == "__main__":
    app.run(debug=True)
