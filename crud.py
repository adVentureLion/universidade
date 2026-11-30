import os
import psycopg2
from psycopg2 import Error
from dotenv import load_dotenv

load_dotenv()

def get_connection():
    variaveis_obrigatorias = ["DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD"]
    faltando = [var for var in variaveis_obrigatorias if not os.getenv(var)]
    if faltando:
        raise EnvironmentError(f"Variáveis ausentes no arquivo .env: {', '.join(faltando)}")

    return psycopg2.connect(
        host=os.getenv("DB_HOST"),
        port=int(os.getenv("DB_PORT")),
        database=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        sslmode="require"
    )


def _executar_update_dinamico(conn, tabela, coluna_pk, valor_pk, colunas_permitidas, **campos):
    dados_validos = {k: v for k, v in campos.items() if k in colunas_permitidas}

    if not dados_validos:
        print(f"[AVISO] Nenhum campo válido informado para atualizar em {tabela}.")
        return

    set_clause = ", ".join([f"{col} = %s" for col in dados_validos.keys()])
    valores = list(dados_validos.values()) + [valor_pk]

    sql = f"UPDATE universidade.{tabela} SET {set_clause} WHERE {coluna_pk} = %s"

    with conn.cursor() as cur:
        cur.execute(sql, valores)
    conn.commit()
    print(f"[UPDATE] {tabela} ({coluna_pk}={valor_pk}) atualizado -> campos: {list(dados_validos.keys())}")




def create_usuario(conn, cpf, nome, data_nasc, emails, telefones, login, senha):
    sql = """
        INSERT INTO universidade.usuario (cpf, nome, data_nascimento, email, telefone, login, senha)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    with conn.cursor() as cur:
        cur.execute(sql, (cpf, nome, data_nasc, emails, telefones, login, senha))
    conn.commit()
    print(f"[INSERT] Usuário '{nome}' (CPF: {cpf}) criado.")

def read_usuario(conn, cpf=None):
    with conn.cursor() as cur:
        if cpf is not None:
            cur.execute("SELECT * FROM universidade.usuario WHERE cpf = %s", (cpf,))
            row = cur.fetchone()
            print(f"[READ] Usuário: {row}")
            return row
        else:
            cur.execute("SELECT cpf, nome, login, email FROM universidade.usuario ORDER BY cpf")
            rows = cur.fetchall()
            print(f"[READ] Total de usuários: {len(rows)}")
            return rows

def update_usuario(conn, cpf, **campos):
    permitidas = {"nome", "data_nascimento", "email", "telefone", "login", "senha"}
    _executar_update_dinamico(conn, "usuario", "cpf", cpf, permitidas, **campos)

def delete_usuario(conn, cpf):
    with conn.cursor() as cur:
        cur.execute("DELETE FROM universidade.usuario WHERE cpf = %s", (cpf,))
    conn.commit()
    print(f"[DELETE] Usuário CPF {cpf} removido.")




def create_professor(conn, mat, cpf, depto, formacao, admissao, jornada, salario):
    sql = """
        INSERT INTO universidade.professor 
        (mat_professor, cpf, departamento, formacao, data_admissao, tipo_jornada_trabalho, salario)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """
    with conn.cursor() as cur:
        cur.execute(sql, (mat, cpf, depto, formacao, admissao, jornada, salario))
    conn.commit()
    print(f"[INSERT] Professor '{mat}' criado.")

def read_professor(conn, mat=None):
    with conn.cursor() as cur:
        if mat is not None:
            cur.execute("""
                SELECT p.mat_professor, u.nome, p.departamento, p.formacao, p.data_admissao, p.tipo_jornada_trabalho, p.salario
                FROM universidade.professor p
                LEFT JOIN universidade.usuario u ON p.cpf = u.cpf
                WHERE p.mat_professor = %s
            """, (mat,))
            row = cur.fetchone()
            print(f"[READ] Professor: {row}")
            return row
        else:
            cur.execute("""
                SELECT p.mat_professor, u.nome, p.departamento, p.formacao, p.tipo_jornada_trabalho
                FROM universidade.professor p
                LEFT JOIN universidade.usuario u ON p.cpf = u.cpf
                ORDER BY p.mat_professor
            """)
            rows = cur.fetchall()
            print(f"[READ] Total de professores: {len(rows)}")
            return rows

def update_professor(conn, mat_professor, **campos):
    permitidas = {"cpf", "departamento", "formacao", "data_admissao", "tipo_jornada_trabalho", "salario"}
    _executar_update_dinamico(conn, "professor", "mat_professor", mat_professor, permitidas, **campos)

def delete_professor(conn, mat):
    with conn.cursor() as cur:
        cur.execute("DELETE FROM universidade.professor WHERE mat_professor = %s", (mat,))
    conn.commit()
    print(f"[DELETE] Professor '{mat}' removido.")




def create_turma(conn, cod_disc, numero, ano, semestre):
    with conn.cursor() as cur:
        cur.execute("""
            INSERT INTO universidade.semestre (ano, semestre) 
            VALUES (%s, %s) ON CONFLICT DO NOTHING
        """, (ano, semestre))

        cur.execute("""
            INSERT INTO universidade.turma (cod_disc, numero, ano, semestre)
            VALUES (%s, %s, %s, %s) RETURNING id_turma
        """, (cod_disc, numero, ano, semestre))
        id_turma = cur.fetchone()[0]
    conn.commit()
    print(f"[INSERT] Turma ID {id_turma} ({cod_disc} - T{numero} {ano}.{semestre}) criada.")
    return id_turma

def read_turma(conn, id_turma=None):
    with conn.cursor() as cur:
        if id_turma is not None:
            cur.execute("SELECT * FROM universidade.turma WHERE id_turma = %s", (id_turma,))
            row = cur.fetchone()
            print(f"[READ] Turma: {row}")
            return row
        else:
            cur.execute("SELECT * FROM universidade.turma ORDER BY id_turma")
            rows = cur.fetchall()
            print(f"[READ] Total de turmas: {len(rows)}")
            return rows

def update_turma(conn, id_turma, **campos):
    permitidas = {"cod_disc", "numero", "ano", "semestre"}
    if "ano" in campos and "semestre" in campos:
        with conn.cursor() as cur:
            cur.execute("""
                INSERT INTO universidade.semestre (ano, semestre) 
                VALUES (%s, %s) ON CONFLICT DO NOTHING
            """, (campos["ano"], campos["semestre"]))
        conn.commit()

    _executar_update_dinamico(conn, "turma", "id_turma", id_turma, permitidas, **campos)

def delete_turma(conn, id_turma):
    with conn.cursor() as cur:
        cur.execute("DELETE FROM universidade.turma WHERE id_turma = %s", (id_turma,))
    conn.commit()
    print(f"[DELETE] Turma ID {id_turma} removida.")




def create_leciona(conn, id_turma, mat_professor):
    with conn.cursor() as cur:
        cur.execute("INSERT INTO universidade.leciona (id_turma, mat_professor) VALUES (%s, %s)", (id_turma, mat_professor))
    conn.commit()
    print(f"[INSERT] Associação Leciona (Turma {id_turma} <-> Prof {mat_professor}) criada.")

def read_leciona(conn, mat_professor=None):
    with conn.cursor() as cur:
        if mat_professor is not None:
            cur.execute("""
                SELECT l.mat_professor, t.id_turma, t.cod_disc, d.nome, t.ano, t.semestre
                FROM universidade.leciona l
                JOIN universidade.turma t ON l.id_turma = t.id_turma
                JOIN universidade.disciplina d ON t.cod_disc = d.cod_disc
                WHERE l.mat_professor = %s
            """, (mat_professor,))
            rows = cur.fetchall()
            print(f"[READ] Turmas lecionadas por {mat_professor}: {rows}")
            return rows
        else:
            cur.execute("SELECT * FROM universidade.leciona ORDER BY id_turma")
            rows = cur.fetchall()
            print(f"[READ] Total de associações leciona: {len(rows)}")
            return rows

def update_leciona(conn, id_turma, mat_professor, novo_id_turma=None, novo_mat_professor=None):
    updates = []
    valores = []
    if novo_id_turma is not None:
        updates.append("id_turma = %s")
        valores.append(novo_id_turma)
    if novo_mat_professor is not None:
        updates.append("mat_professor = %s")
        valores.append(novo_mat_professor)

    if not updates:
        print("[AVISO] Nenhum novo valor informado para atualizar em leciona.")
        return

    valores.extend([id_turma, mat_professor])
    sql = f"UPDATE universidade.leciona SET {', '.join(updates)} WHERE id_turma = %s AND mat_professor = %s"

    with conn.cursor() as cur:
        cur.execute(sql, valores)
    conn.commit()
    print(f"[UPDATE] leciona ({id_turma}, {mat_professor}) atualizado com sucesso.")

def delete_leciona(conn, id_turma, mat_professor):
    with conn.cursor() as cur:
        cur.execute("DELETE FROM universidade.leciona WHERE id_turma = %s AND mat_professor = %s", (id_turma, mat_professor))
    conn.commit()
    print(f"[DELETE] Associação Leciona (Turma {id_turma} <-> Prof {mat_professor}) removida.")




if __name__ == "__main__":
    conn = None
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute("SELECT version();")
            print("Conectado com sucesso:", cur.fetchone()[0])

            # Sincroniza a sequence de turma antes de inserir
            cur.execute("SELECT setval('universidade.seq_turma', COALESCE((SELECT MAX(id_turma) FROM universidade.turma), 1));")
        conn.commit()

        print("\n1. INSERÇÕES ===")
        create_usuario(conn, 99988877700, "Prof Teste AWS", "1985-06-15", ["teste@ufs.br"], ["79999990000"], "profteste", "123456")
        create_professor(conn, "P999", 99988877700, "DCOMP", "Doutorado", "2024-01-10", "DE", 8500.0)
        id_nova_turma = create_turma(conn, "COMP0311", 99, 2026, 2)
        create_leciona(conn, id_nova_turma, "P999")
        input("\n>>> Dados inseridos! Pressione ENTER para a proxima etapa")

        print("\n2. LEITURAS ===")
        read_usuario(conn, 99988877700)
        read_professor(conn, "P999")
        read_turma(conn, id_nova_turma)
        read_leciona(conn, "P999")
        input("\n>>> Dados lidos! Pressione ENTER para a proxima etapa")

        print("\n3. ATUALIZAÇÕES ===")
        update_usuario(
            conn,
            cpf=99988877700,
            nome="Prof Teste AWS Atualizado",
            email=["novo@ufs.br", "contato@dcomp.ufs.br"],
            telefone=["79988887777"]
        )
        update_professor(
            conn,
            mat_professor="P999",
            departamento="DMA",
            formacao="Doutorado",
            tipo_jornada_trabalho="40h",
            salario=9500.0
        )
        update_turma(
            conn,
            id_turma=id_nova_turma,
            cod_disc="COMP0212",
            numero=88
        )
        update_leciona(
            conn,
            id_turma=id_nova_turma,
            mat_professor="P999",
            novo_mat_professor="P100"
        )
        read_leciona(conn, "P100")
        input("\n>>> Dados atualizados! Pressione ENTER para a proxima etapa")

        print("\n4. REMOÇÕES ===")
        delete_leciona(conn, id_nova_turma, "P100")
        delete_turma(conn, id_nova_turma)
        delete_professor(conn, "P999")
        delete_usuario(conn, 99988877700)
        input("\n>>> Dados removidos! Pressione ENTER para a proxima etapa")

    except (Error, EnvironmentError) as e:
        print(f"Erro: {e}")
        if conn:
            conn.rollback()
    finally:
        if conn:
            conn.close()