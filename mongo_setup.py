import os
from pymongo import MongoClient, ASCENDING
from dotenv import load_dotenv

load_dotenv()

def get_mongo_db():
    uri = os.getenv("MONGO_URI")
    if not uri:
        raise EnvironmentError("Variável MONGO_URI ausente no .env")
    client = MongoClient(uri)
    return client[os.getenv("MONGO_DB", "universidade_nosql")]

SCHEMAS = {
    "usuario": {
        "bsonType": "object",
        "required": ["cpf", "nome"],
        "properties": {
            "cpf": {"bsonType": ["long", "int"]},
            "nome": {"bsonType": "string", "maxLength": 100},
            "data_nascimento": {"bsonType": ["string", "null"]},
            "email": {"bsonType": ["array", "null"], "items": {"bsonType": "string"}},
            "telefone": {"bsonType": ["array", "null"], "items": {"bsonType": "string"}},
            "login": {"bsonType": ["string", "null"], "maxLength": 45},
            "senha": {"bsonType": ["string", "null"], "maxLength": 32}
        }
    },
    "professor": {
        "bsonType": "object",
        "required": ["mat_professor"],
        "properties": {
            "mat_professor": {"bsonType": "string", "maxLength": 7},
            "cpf": {"bsonType": ["long", "int", "null"]},
            "departamento": {"bsonType": ["string", "null"], "maxLength": 5},
            "formacao": {"enum": ["Graduação", "Especialização", "Mestrado", "Doutorado", None]},
            "data_admissao": {"bsonType": ["string", "null"]},
            "tipo_jornada_trabalho": {"enum": ["20h", "40h", "DE", None]},
            "salario": {"bsonType": ["double", "int", "null"], "minimum": 0}
        }
    },
    "departamento": {
        "bsonType": "object",
        "required": ["cod_depto", "nome"],
        "properties": {
            "cod_depto": {"bsonType": "string", "maxLength": 5},
            "nome": {"bsonType": "string", "maxLength": 50},
            "chefe": {"bsonType": ["string", "null"], "maxLength": 7},
            "orcamento": {"bsonType": ["double", "int", "null"], "minimum": 0, "exclusiveMinimum": True},
            "comissal": {"bsonType": ["double", "int", "null"]}
        }
    },
    "curso": {
        "bsonType": "object",
        "required": ["idCurso", "nome", "turno"],
        "properties": {
            "idCurso": {"bsonType": "int"},
            "nome": {"bsonType": "string", "maxLength": 100},
            "grau": {"enum": ["Bacharelado", "Licenciatura Plena", None]},
            "turno": {"enum": ["Matutino", "Vespertino", "Noturno", "Turno Indefinido"]},
            "campus": {"bsonType": ["string", "null"], "maxLength": 100},
            "nivel": {"enum": ["Graduação", "Mestrado", "Doutorado", "Lato", None]}
        }
    },
    "estudante": {
        "bsonType": "object",
        "required": ["mat_estudante"],
        "properties": {
            "mat_estudante": {"bsonType": "string", "maxLength": 7},
            "cpf": {"bsonType": ["long", "int", "null"]},
            "mc": {"bsonType": ["double", "int", "null"], "minimum": 0, "maximum": 10},
            "ano_ingresso": {"bsonType": ["int", "null"]}
        }
    },
    "vinculo": {
        "bsonType": "object",
        "required": ["idVinculo"],
        "properties": {
            "idVinculo": {"bsonType": "int"},
            "mat_estudante": {"bsonType": ["string", "null"], "maxLength": 7},
            "curso": {"bsonType": ["int", "null"]},
            "data_entrada": {"bsonType": ["string", "null"]},
            "status": {"enum": ["Ativo", "Cancelada", "Formando", "Graduado", None]},
            "data_saida": {"bsonType": ["string", "null"]}
        }
    },
    "projeto": {
        "bsonType": "object",
        "required": ["id_projeto"],
        "properties": {
            "id_projeto": {"bsonType": "int"},
            "descricao": {"bsonType": ["string", "null"]}
        }
    },
    "plano": {
        "bsonType": "object",
        "required": ["id_projeto", "mat_estudante", "ano"],
        "properties": {
            "id_projeto": {"bsonType": "int"},
            "mat_professor": {"bsonType": ["string", "null"]},
            "mat_estudante": {"bsonType": "string"},
            "ano": {"bsonType": "int"}
        }
    },
    "disciplina": {
        "bsonType": "object",
        "required": ["cod_disc", "nome"],
        "properties": {
            "cod_disc": {"bsonType": "string", "maxLength": 8},
            "nome": {"bsonType": "string", "maxLength": 40},
            "pre_req": {"bsonType": ["string", "null"]},
            "creditos": {"bsonType": ["int", "null"], "minimum": 1, "maximum": 11},
            "depto_responsavel": {"bsonType": ["string", "null"]}
        }
    },
    "semestre": {
        "bsonType": "object",
        "required": ["ano", "semestre"],
        "properties": {
            "ano": {"bsonType": "int"},
            "semestre": {"bsonType": "int"},
            "data_inicio": {"bsonType": ["string", "null"]},
            "data_fom": {"bsonType": ["string", "null"]}
        }
    },
    "sala": {
        "bsonType": "object",
        "required": ["id_sala"],
        "properties": {
            "id_sala": {"bsonType": "int"},
            "descricao": {"bsonType": ["string", "null"]}
        }
    },
    "horario": {
        "bsonType": "object",
        "required": ["id_horario", "dia", "slot"],
        "properties": {
            "id_horario": {"bsonType": "int"},
            "dia": {"bsonType": "string"},
            "slot": {"bsonType": "int"}
        }
    },
    "turma": {
        "bsonType": "object",
        "required": ["id_turma", "cod_disc"],
        "properties": {
            "id_turma": {"bsonType": "int"},
            "cod_disc": {"bsonType": "string"},
            "numero": {"bsonType": ["int", "null"]},
            "ano": {"bsonType": ["int", "null"]},
            "semestre": {"bsonType": ["int", "null"]}
        }
    },
    "leciona": {
        "bsonType": "object",
        "required": ["id_turma", "mat_professor"],
        "properties": {
            "id_turma": {"bsonType": "int"},
            "mat_professor": {"bsonType": "string"}
        }
    },
    "alocacao": {
        "bsonType": "object",
        "required": ["id_turma", "id_horario"],
        "properties": {
            "id_turma": {"bsonType": "int"},
            "id_horario": {"bsonType": "int"},
            "id_sala": {"bsonType": ["int", "null"]}
        }
    },
    "cursa": {
        "bsonType": "object",
        "required": ["mat_estudante", "id_turma"],
        "properties": {
            "mat_estudante": {"bsonType": "string"},
            "id_turma": {"bsonType": "int"},
            "nota": {"bsonType": ["double", "int", "null"]}
        }
    }
}

INDICES_UNICOS = {
    "usuario": [[("cpf", ASCENDING)], [("login", ASCENDING)]],
    "professor": [[("mat_professor", ASCENDING)], [("cpf", ASCENDING)]],
    "departamento": [[("cod_depto", ASCENDING)]],
    "curso": [[("idCurso", ASCENDING)], [("nome", ASCENDING), ("turno", ASCENDING), ("campus", ASCENDING), ("nivel", ASCENDING)]],
    "estudante": [[("mat_estudante", ASCENDING)], [("cpf", ASCENDING)]],
    "vinculo": [[("idVinculo", ASCENDING)]],
    "projeto": [[("id_projeto", ASCENDING)]],
    "plano": [[("mat_estudante", ASCENDING), ("ano", ASCENDING)]],
    "disciplina": [[("cod_disc", ASCENDING)]],
    "semestre": [[("ano", ASCENDING), ("semestre", ASCENDING)]],
    "sala": [[("id_sala", ASCENDING)]],
    "horario": [[("id_horario", ASCENDING)]],
    "turma": [[("id_turma", ASCENDING)], [("cod_disc", ASCENDING), ("numero", ASCENDING), ("semestre", ASCENDING), ("ano", ASCENDING)]],
    "leciona": [[("id_turma", ASCENDING), ("mat_professor", ASCENDING)]],
    "alocacao": [[("id_turma", ASCENDING), ("id_horario", ASCENDING)], [("id_horario", ASCENDING), ("id_sala", ASCENDING)]],
    "cursa": [[("mat_estudante", ASCENDING), ("id_turma", ASCENDING)]]
}

def criar_estrutura_mongo():
    mongo_db = get_mongo_db()

    for colecao, schema in SCHEMAS.items():
        mongo_db.drop_collection(colecao)
        mongo_db.create_collection(
            colecao,
            validator={"$jsonSchema": schema},
            validationLevel="strict",
            validationAction="error"
        )

        for idx in INDICES_UNICOS.get(colecao, []):
            mongo_db[colecao].create_index(idx, unique=True, sparse=True)

        print(f"[OK] Coleção '{colecao}': validador $jsonSchema e índices criados.")

    print("\nEstrutura completa das 16 coleções criada com sucesso!")

if __name__ == "__main__":
    criar_estrutura_mongo()