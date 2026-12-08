from datetime import date
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    Flowable,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "Plataforma_Publicacao_de_Livros.pdf"
INK = colors.HexColor("#173b36")
PINK = colors.HexColor("#e94d8b")
PALE = colors.HexColor("#f7f3ec")
MUTED = colors.HexColor("#65756e")


class AccentRule(Flowable):
    def __init__(self, width=170 * mm, color=PINK):
        super().__init__()
        self.width = width
        self.height = 5 * mm
        self.color = color

    def draw(self):
        self.canv.setFillColor(self.color)
        self.canv.roundRect(0, 1 * mm, self.width, 1.3 * mm, 0.6 * mm, fill=1, stroke=0)


def make_styles():
    base = getSampleStyleSheet()
    base.add(
        ParagraphStyle(
            "CoverTitle", parent=base["Title"], fontName="Helvetica-Bold", fontSize=27,
            leading=33, textColor=INK, alignment=TA_LEFT, spaceAfter=8 * mm,
        )
    )
    base.add(
        ParagraphStyle(
            "CoverSub", parent=base["Normal"], fontSize=14, leading=20,
            textColor=PINK, spaceAfter=8 * mm,
        )
    )
    base.add(
        ParagraphStyle(
            "Section", parent=base["Heading1"], fontName="Helvetica-Bold", fontSize=17,
            leading=22, textColor=INK, spaceBefore=5 * mm, spaceAfter=3 * mm,
            keepWithNext=True,
        )
    )
    base.add(
        ParagraphStyle(
            "Subsection", parent=base["Heading2"], fontName="Helvetica-Bold", fontSize=11,
            leading=14, textColor=INK, spaceBefore=3 * mm, spaceAfter=2 * mm,
            keepWithNext=True,
        )
    )
    base.add(
        ParagraphStyle(
            "BodyKogui", parent=base["BodyText"], fontSize=9.2, leading=13.5,
            textColor=colors.HexColor("#263a34"), spaceAfter=2.5 * mm,
        )
    )
    base.add(
        ParagraphStyle(
            "SmallKogui", parent=base["BodyText"], fontSize=7.7, leading=10.5,
            textColor=MUTED, spaceAfter=1.5 * mm,
        )
    )
    base.add(
        ParagraphStyle(
            "TableHead", parent=base["BodyText"], fontName="Helvetica-Bold", fontSize=8,
            leading=10, textColor=colors.white,
        )
    )
    base.add(
        ParagraphStyle(
            "TableCell", parent=base["BodyText"], fontSize=7.6, leading=10,
            textColor=colors.HexColor("#263a34"),
        )
    )
    base.add(
        ParagraphStyle(
            "Claim", parent=base["BodyText"], fontName="Helvetica-Bold", fontSize=10,
            leading=14, textColor=INK, borderColor=PINK, borderWidth=1,
            borderPadding=8, backColor=PALE, spaceBefore=2 * mm, spaceAfter=3 * mm,
        )
    )
    base.add(
        ParagraphStyle(
            "CenterSmall", parent=base["SmallKogui"], alignment=TA_CENTER,
        )
    )
    return base


STYLES = make_styles()


def p(text: str, style="BodyKogui") -> Paragraph:
    return Paragraph(text, STYLES[style])


def cell(text: str, header=False) -> Paragraph:
    return p(text, "TableHead" if header else "TableCell")


def make_table(headers, rows, widths, repeat=True):
    data = [[cell(str(item), header=True) for item in headers]]
    data.extend([[cell(str(item)) for item in row] for row in rows])
    table = Table(data, colWidths=widths, repeatRows=1 if repeat else 0, hAlign="LEFT")
    table.setStyle(
        TableStyle(
            [
                ("BACKGROUND", (0, 0), (-1, 0), INK),
                ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, PALE]),
                ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#d9ddd8")),
                ("VALIGN", (0, 0), (-1, -1), "TOP"),
                ("LEFTPADDING", (0, 0), (-1, -1), 6),
                ("RIGHTPADDING", (0, 0), (-1, -1), 6),
                ("TOPPADDING", (0, 0), (-1, -1), 6),
                ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
            ]
        )
    )
    return table


def decorate(canvas, document):
    canvas.saveState()
    width, height = A4
    if document.page > 1:
        canvas.setStrokeColor(colors.HexColor("#e4e0d7"))
        canvas.line(20 * mm, height - 16 * mm, width - 20 * mm, height - 16 * mm)
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(MUTED)
        canvas.drawString(20 * mm, height - 12.5 * mm, "KOGUI LIVROS · DOCUMENTAÇÃO DO PROJETO")
    canvas.setStrokeColor(colors.HexColor("#e4e0d7"))
    canvas.line(20 * mm, 15 * mm, width - 20 * mm, 15 * mm)
    canvas.setFont("Helvetica", 8)
    canvas.setFillColor(MUTED)
    canvas.drawString(20 * mm, 10 * mm, f"Edição gerada em {date.today().isoformat()}")
    canvas.drawRightString(width - 20 * mm, 10 * mm, f"Página {document.page}")
    canvas.restoreState()


def build_document():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    doc = SimpleDocTemplate(
        str(OUTPUT), pagesize=A4, rightMargin=20 * mm, leftMargin=20 * mm,
        topMargin=22 * mm, bottomMargin=22 * mm,
        title="Plataforma de Publicação de Livros — Documentação e Assurance",
        author="Kogui Livros",
        subject="Documentação da API, Portal, requisitos e evidências de verificação",
    )
    story = []

    story.extend(
        [
            Spacer(1, 27 * mm),
            p("KOGUI <font color='#e94d8b'>LIVROS</font> · DOCUMENTAÇÃO TÉCNICA", "SmallKogui"),
            Spacer(1, 12 * mm),
            p("Plataforma de<br/>Publicação de Livros", "CoverTitle"),
            p("API, portal, operação e evidências de validação", "CoverSub"),
            AccentRule(),
            Spacer(1, 15 * mm),
            p(
                "Documento de referência para avaliação do teste FullStack Kogui. "
                "Descreve o contexto, as decisões, os fluxos por perfil, as interfaces e as evidências disponíveis.",
                "BodyKogui",
            ),
            Spacer(1, 7 * mm),
            make_table(
                ["Item", "Valor"],
                [
                    ("Versão do documento", "1.0"),
                    ("Data de geração", date.today().isoformat()),
                    ("Stack", "Python 3.13 · FastAPI · Angular · SQLite / PostgreSQL"),
                    ("Repositório", "github.com/mc4rvalho/teste-desenvolvedor_fullstack-kogui"),
                ],
                [47 * mm, 113 * mm],
            ),
            Spacer(1, 10 * mm),
            p(
                "A organização deste documento usa contexto, claims e evidências como uma estrutura de assurance "
                "inspirada pela ISO/IEC/IEEE 15026-4:2021. Isto não representa certificação nem reprodução "
                "do texto normativo; a edição trata de assurance de sistemas e software ao longo do ciclo de vida.",
                "SmallKogui",
            ),
            PageBreak(),
        ]
    )

    story += [
        p("1. Contexto e escopo", "Section"),
        p(
            "A aplicação permite que visitantes descubram livros disponíveis, leitores mantenham favoritos, "
            "escritores publiquem suas próprias obras e BackOffice cadastre escritores e administre publicações. "
            "As regras de acesso e validação são executadas na API FastAPI."
        ),
        p("Claim C0 — objetivo de assurance", "Subsection"),
        p(
            "C0: A implementação candidata atende aos fluxos funcionais e controles explicitados no teste Kogui, "
            "dentro do escopo de uma aplicação local e dos cenários cobertos pelos testes automatizados.",
            "Claim",
        ),
        p(
            "Contexto: o banco pode ser SQLite para execução simples ou PostgreSQL em Compose. A API cria tabelas "
            "no startup; arquivos de imagem ficam em armazenamento local/volume. O deploy em Render e Vercel não "
            "faz parte das evidências deste documento."
        ),
        p("Claims e evidências", "Subsection"),
        make_table(
            ["Claim", "Subclaim", "Evidência no repositório"],
            [
                ("C0", "C1 — perfis e operações funcionais", "Rotas FastAPI, serviços Angular e testes em backend/tests/test_api.py."),
                ("C0", "C2 — validação no servidor", "Validação de três imagens, filtros e autorização por Depends; testes de 401/403/404/422."),
                ("C0", "C3 — persistência do domínio", "Modelos Usuario, Livro, ImagemLivro, Favorito e chaves estrangeiras."),
                ("C0", "C4 — segurança", "Argon2, JWT, variáveis de ambiente, perfis e credenciais fora do Git."),
                ("C0", "C5 — execução e entrega", "README, Docker Compose, PDF, testes e histórico de commits público."),
            ],
            [15 * mm, 50 * mm, 95 * mm],
        ),
        p("2. Arquitetura e decisões", "Section"),
        make_table(
            ["Camada", "Responsabilidade", "Tecnologia"],
            [
                ("Portal", "Interface responsiva, formulários, catálogo e painéis por perfil.", "Angular standalone, TypeScript, SCSS."),
                ("API", "Validação, autenticação, autorização, catálogo e upload.", "Python, FastAPI, Pydantic."),
                ("Serviços", "Hash de senhas, armazenamento de imagens, seed inicial.", "pwdlib/Argon2, python-jose."),
                ("Persistência", "Usuários, livros, imagens e favoritos.", "SQLAlchemy; SQLite ou PostgreSQL."),
            ],
            [28 * mm, 80 * mm, 52 * mm],
        ),
        p("Decisões relevantes", "Subsection"),
        p(
            "• O banco usa nomes de tabela e colunas alinhados ao UML (Usuario, Livro, ImagemLivro, Favorito; "
            "IDs como IDUsuario e IDLivro).<br/>"
            "• A relação Favorito usa chave composta (IDUsuario, IDLivro), impedindo duplicatas.<br/>"
            "• A disponibilidade do livro filtra catálogo, autocomplete e favoritos; escritor dono e BackOffice "
            "podem consultar itens ocultos.<br/>"
            "• A aplicação cria schema com SQLAlchemy create_all na inicialização, uma forma de inicialização "
            "permitida pelo enunciado.<br/>"
            "• JWT_SECRET_KEY, senhas iniciais e credenciais PostgreSQL vêm de backend/.env, que é ignorado pelo Git."
        ),
        PageBreak(),
    ]

    story += [
        p("3. Perfis e uso do portal", "Section"),
        make_table(
            ["Perfil", "Como obter acesso", "O que pode fazer"],
            [
                ("Visitante", "Acessar o portal sem login.", "Listar, filtrar e pesquisar livros disponíveis; usar autocomplete."),
                ("Leitor", "Criar conta no portal.", "Tudo do visitante; favoritar, desfavoritar e consultar a própria estante."),
                ("Escritor", "Usar conta demo ou ser cadastrado pelo BackOffice.", "Explorar o catálogo público e abrir livros disponíveis de outros autores; no painel, listar, publicar, editar e controlar visibilidade apenas das próprias obras. Imagens podem ser adicionadas em etapas ou removidas mantendo o mínimo de três."),
                ("BackOffice", "Conta administrativa criada pelo seed inicial.", "Cadastrar escritores; listar e editar todas as publicações."),
            ],
            [24 * mm, 48 * mm, 88 * mm],
        ),
        p("Fluxo de demonstração", "Subsection"),
        p(
            "1. Como visitante, pesquise por título ou autora e percorra páginas do catálogo.<br/>"
            "2. Crie uma conta de leitor e faça login; favorite e remova um livro, depois abra Meus favoritos.<br/>"
            "3. Entre como demo_writer para editar os livros demonstrativos; ou entre como admin, cadastre "
            "um escritor e use essa conta para publicar um livro com pelo menos três imagens.<br/>"
            "4. Entre como BackOffice e edite a publicação de qualquer escritor, inclusive a disponibilidade.<br/>"
            "5. Desative a disponibilidade e confirme que o livro some do catálogo público, mas permanece "
            "na listagem do escritor e do BackOffice."
        ),
        p("4. Modelo de dados", "Section"),
        make_table(
            ["Entidade", "Atributos principais", "Relacionamentos / restrições"],
            [
                ("Usuario", "IDUsuario, Nome, Email, Login, SenhaHash, Perfil, Ativo, CriadoEm", "Email e Login únicos; perfil LEITOR/ESCRITOR/BACKOFFICE."),
                ("Livro", "IDLivro, Nome, Descricao, Disponivel, IDUsuario, CriadoEm, AtualizadoEm", "Um escritor publica zero ou mais livros."),
                ("ImagemLivro", "IDImagemLivro, IDLivro, Caminho, Ordem", "Composição de Livro; mínimo de três aplicado na API."),
                ("Favorito", "IDUsuario, IDLivro, CriadoEm", "Chave primária composta; associa leitor e livro."),
            ],
            [29 * mm, 67 * mm, 64 * mm],
        ),
        p("5. API REST", "Section"),
        make_table(
            ["Método e rota", "Acesso", "Uso"],
            [
                ("POST /api/auth/register", "Público", "Autocadastro de leitor."),
                ("POST /api/auth/login", "Público", "Login por login/e-mail; devolve JWT."),
                ("GET /api/auth/me", "Autenticado", "Perfil e dados do usuário atual."),
                ("GET /api/books", "Público", "Catálogo com q/title, author, page e page_size."),
                ("GET /api/books/autocomplete?q=...", "Público", "Sugestões de título e autor."),
                ("GET /api/books/{id}", "Público / dono / BO", "Detalhe disponível; item oculto é restrito."),
                ("GET/POST/DELETE /api/favorites", "LEITOR", "Consultar, adicionar ou remover favoritos."),
                ("GET/POST /api/writer/books", "ESCRITOR", "Listar obras próprias e publicar multipart/form-data."),
                ("PUT /api/writer/books/{id}", "ESCRITOR dono", "Atualizar dados; adicionar arquivos em etapas e remover imagens existentes, mantendo três no total."),
                ("PATCH /api/writer/books/{id}/visibility", "ESCRITOR dono", "Definir disponibilidade."),
                ("GET/POST /api/backoffice/writers", "BACKOFFICE", "Listar e cadastrar escritores."),
                ("GET /api/backoffice/books", "BACKOFFICE", "Listar todas as publicações."),
                ("PUT /api/backoffice/books/{id}", "BACKOFFICE", "Editar qualquer livro."),
            ],
            [68 * mm, 33 * mm, 59 * mm],
        ),
        PageBreak(),
    ]

    story += [
        p("6. Regras de negócio, segurança e respostas", "Section"),
        make_table(
            ["Regra", "Comportamento esperado", "Evidência"],
            [
                ("Imagens", "Nome/descrição obrigatórios; mínimo três; JPEG/PNG/WEBP até 5 MB.", "Validação no endpoint/serviço; teste para quantidade insuficiente."),
                ("Autoria", "IDUsuario é sempre o escritor autenticado ao criar.", "Endpoint de escritor não aceita IDUsuario do cliente."),
                ("Disponibilidade", "Visitante/leitor não recebe livros ocultos.", "Filtro em catálogo/autocomplete/favoritos e 404 no detalhe."),
                ("Favoritos", "Somente leitor; sem duplicação; livro precisa estar disponível para adicionar.", "Chave composta e dependência de perfil."),
                ("Senhas", "Argon2; nunca retornadas por schemas públicos.", "pwdlib e respostas UserPublic."),
                ("Tokens", "JWT assinado, expiração configurável e segredo obrigatório no ambiente.", "python-jose e JWT_SECRET_KEY."),
                ("Autorização", "Cada endpoint protegido valida perfil; escritor só altera seus livros.", "Depends, proprietário e testes 401/403."),
            ],
            [29 * mm, 73 * mm, 58 * mm],
        ),
        p("Status HTTP documentados", "Subsection"),
        p(
            "200 sucesso/leitura/atualização; 201 cadastro/criação; 204 remoção; 401 falta ou erro de autenticação; "
            "403 perfil sem permissão; 404 recurso indisponível ou inexistente; 409 duplicidade de e-mail/login; "
            "413 arquivo maior que o limite; 422 validação de entrada e quantidade mínima de imagens."
        ),
        p("7. Evidências de validação", "Section"),
        p(
            "Os testes automatizados cobrem cadastro, hash implícito na autenticação, login, consulta /me, "
                "restrição de rotas sem token, permissões de escritor/BackOffice, upload, adição e remoção de imagens com o mínimo de três, "
            "favoritos, visibilidade, busca, autocomplete, paginação e seed idempotente. O teste unitário Angular "
            "confirma a renderização do catálogo e da mensagem da capivara."
        ),
        p(
            "Comandos de execução e verificação estão no README. A documentação OpenAPI executável fica em "
            "http://localhost:8000/docs. A evidência de build é gerada por <font name='Courier'>npm.cmd run build</font>.",
            "BodyKogui",
        ),
        p("8. Operação local e contêiner", "Section"),
        p(
            "Modo simples: API FastAPI com SQLite local e Angular via npm. Modo diferencial: "
            "<font name='Courier'>docker compose --env-file backend/.env up --build -d</font> inicia a API "
            "com PostgreSQL persistente e volume para imagens. Nesta máquina, a imagem da API foi construída, "
            "o PostgreSQL ficou healthy e os endpoints de catálogo, Escritor e BackOffice responderam. "
            "Para parar sem remover dados: "
            "<font name='Courier'>docker compose --env-file backend/.env down</font>."
        ),
        p("Limites e riscos conhecidos", "Subsection"),
        p(
            "O seed cria três livros de demonstração e um escritor de demonstração; senhas são escolhidas no .env. "
            "Tabelas são inicializadas via create_all, sem histórico de migrações. O armazenamento de imagens é "
            "local/volume; um deploy escalado deve usar armazenamento compartilhado de objetos. Render/Vercel e "
            "o envio público ainda não foram executados ou validados. A estrutura deste documento não constitui "
            "certificação de conformidade com a norma."
        ),
        p("Referências", "Section"),
        p(
            "• Teste Desenvolvedor FullStack Kogui, Plataforma de Publicação de Livros, PDF fornecido pelo candidato.<br/>"
            "• ISO/IEC/IEEE 15026-4:2021, <i>Systems and software engineering — Systems and software assurance — "
            "Part 4: Assurance in the life cycle</i>. Página do editor: "
            "<link href='https://www.iso.org/standard/74396.html' color='#c84b7c'>iso.org/standard/74396.html</link>.<br/>"
            "• OpenAPI gerado pela API FastAPI em /openapi.json."
        ),
        Spacer(1, 4 * mm),
        p("Boa sorte! Que cada história encontre seu leitor.", "CenterSmall"),
    ]

    doc.build(story, onFirstPage=decorate, onLaterPages=decorate)
    return OUTPUT


if __name__ == "__main__":
    print(build_document())
