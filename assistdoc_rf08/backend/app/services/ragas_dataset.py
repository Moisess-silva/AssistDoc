# Dataset de teste para avaliação RAGAS
# 20 perguntas baseadas nos documentos da UNIFACISA

DATASET = [
    {
        "question": "Posso trancar uma disciplina depois do prazo se tiver atestado medico?",
        "ground_truth": (
            "Sim. O Art. 12 do Regimento Academico permite o trancamento fora do prazo "
            "em casos de doenca grave ou internacao hospitalar, comprovada por atestado medico com CRM. "
            "O requerimento deve ser protocolado na Secretaria em ate 5 dias uteis apos o retorno."
        ),
    },
    {
        "question": "Qual e o prazo para solicitar aproveitamento de estudos?",
        "ground_truth": (
            "O prazo e de ate 30 dias apos o inicio das aulas do semestre em que o estudante ingressar "
            "ou reingresso, conforme Art. 16 do Regimento Academico."
        ),
    },
    {
        "question": "Quais sao os criterios para obter bolsa permanencia em 2026?",
        "ground_truth": (
            "Os criterios sao: renda familiar per capita de ate 1,5 salario minimo, "
            "CRA igual ou superior a 6,0, frequencia minima de 85% no semestre anterior "
            "e ausencia de outra bolsa similar. Valor: R$ 400,00 mensais."
        ),
    },
    {
        "question": "Quantas vezes posso trancar a matricula durante o curso?",
        "ground_truth": (
            "O estudante pode trancar por no maximo 2 semestres consecutivos "
            "ou 4 semestres alternados durante todo o curso, conforme Art. 13 do Regimento."
        ),
    },
    {
        "question": "Qual a nota minima para aprovacao nas disciplinas?",
        "ground_truth": (
            "A nota minima para aprovacao e 6,0 em escala de 0 a 10. "
            "Estudantes com nota entre 4,0 e 5,9 e frequencia minima de 75% "
            "tem direito a Prova Final, conforme Art. 20 e 21 do Regimento."
        ),
    },
    {
        "question": "Como solicitar segunda chamada de prova?",
        "ground_truth": (
            "O requerimento deve ser protocolado na Secretaria em ate 3 dias uteis apos a prova, "
            "com documentacao comprobatoria. Motivos aceitos: doenca, internacao, "
            "falecimento de familiar de primeiro grau, servico militar ou determinacao judicial."
        ),
    },
    {
        "question": "Qual a frequencia minima obrigatoria para aprovacao?",
        "ground_truth": (
            "A frequencia minima exigida para aprovacao em qualquer disciplina e de 75% "
            "das aulas ministradas, independentemente do aproveitamento academico, conforme Art. 22."
        ),
    },
    {
        "question": "Quando ocorre a colacao de grau no semestre 2026.1?",
        "ground_truth": (
            "A colacao de grau das turmas concluintes do semestre 2026.1 "
            "esta prevista para o dia 11 de julho de 2026."
        ),
    },
    {
        "question": "Qual o prazo para trancamento de disciplinas no semestre 2026.1?",
        "ground_truth": (
            "O prazo para trancamento de disciplinas isoladas no semestre 2026.1 "
            "e 20 de fevereiro de 2026, correspondendo a 4a semana letiva."
        ),
    },
    {
        "question": "Quais documentos sao necessarios para a matricula inicial?",
        "ground_truth": (
            "Sao necessarios: historico escolar do ensino medio, certificado de conclusao "
            "do ensino medio, documento de identidade e CPF, comprovante de residencia "
            "e foto 3x4 recente, conforme Art. 8 do Regimento."
        ),
    },
    {
        "question": "O uso de inteligencia artificial em trabalhos academicos e permitido?",
        "ground_truth": (
            "Sim, o uso de IA e permitido desde que devidamente declarado, "
            "conforme Resolucao COU n. 006/2025. O estudante deve indicar as ferramentas utilizadas. "
            "E vedada a submissao de textos integralmente gerados por IA sem contribuicao intelectual propria."
        ),
    },
    {
        "question": "Qual e a carga horaria total do curso de ADS?",
        "ground_truth": (
            "O curso de Analise e Desenvolvimento de Sistemas tem duracao de 5 semestres, "
            "totalizando 2.000 horas de carga horaria, incluindo disciplinas teoricas, "
            "praticas, atividades complementares e estagio supervisionado."
        ),
    },
    {
        "question": "Quantas horas de atividades complementares o aluno deve cumprir?",
        "ground_truth": (
            "O estudante deve cumprir 200 horas de Atividades Complementares ao longo do curso, "
            "incluindo eventos academicos, certificacoes, monitoria, publicacoes e projetos de extensao."
        ),
    },
    {
        "question": "A partir de qual semestre posso realizar o estagio supervisionado?",
        "ground_truth": (
            "O Estagio Supervisionado pode ser realizado a partir do 4o semestre, "
            "com carga horaria obrigatoria de 160 horas."
        ),
    },
    {
        "question": "Estudantes com deficiencia tem direito a tempo adicional nas provas?",
        "ground_truth": (
            "Sim. Estudantes com laudo medico entregue na Secretaria Academica ate o 15o dia letivo "
            "tem direito a 25% de tempo adicional nas avaliacoes, conforme Resolucao COU n. 004/2025."
        ),
    },
    {
        "question": "O que acontece se eu nao renovar a matricula no prazo?",
        "ground_truth": (
            "O estudante que nao renovar a matricula tera sua vaga cancelada, "
            "podendo solicitar reintegracao em ate 2 semestres subsequentes, "
            "sujeito a disponibilidade de vagas, conforme Art. 7 do Regimento."
        ),
    },
    {
        "question": "Posso aproveitar emprego formal na area como estagio?",
        "ground_truth": (
            "Sim. E possivel aproveitar empregos formais na area como estagio, "
            "mediante comprovacao por CTPS e declaracao do empregador."
        ),
    },
    {
        "question": "Qual o prazo de emissao do historico escolar?",
        "ground_truth": (
            "O historico escolar e emitido em 3 dias uteis. "
            "A primeira via de cada semestre e gratuita; vias adicionais tem custo conforme tabela."
        ),
    },
    {
        "question": "Quando e o recesso de Carnaval no semestre 2026.1?",
        "ground_truth": (
            "O recesso de Carnaval no semestre 2026.1 ocorre nos dias 02 a 04 de marco de 2026."
        ),
    },
    {
        "question": "Quais sao os requisitos para monitoria academica no edital 2025.2?",
        "ground_truth": (
            "Os requisitos sao: ter cursado a disciplina com nota >= 8,0, "
            "nao estar cursando a disciplina no mesmo semestre, "
            "disponibilidade de 10 horas semanais e CRA global >= 7,0."
        ),
    },
]
