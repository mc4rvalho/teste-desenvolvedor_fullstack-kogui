import { HttpTestingController, provideHttpClientTesting } from '@angular/common/http/testing';
import { provideHttpClient } from '@angular/common/http';
import { TestBed } from '@angular/core/testing';

import { App } from './app';

describe('App', () => {
  let http: HttpTestingController;

  beforeEach(async () => {
    await TestBed.configureTestingModule({
      imports: [App],
      providers: [provideHttpClient(), provideHttpClientTesting()],
    }).compileComponents();
    http = TestBed.inject(HttpTestingController);
  });

  afterEach(() => {
    http.verify();
    localStorage.clear();
  });

  it('renders the public catalog and the capybara good-luck message', async () => {
    const fixture = TestBed.createComponent(App);
    fixture.detectChanges();
    http
      .expectOne(
        (request) =>
          request.url === 'http://localhost:8000/api/books' && request.params.get('page') === '1',
      )
      .flush([]);
    await fixture.whenStable();
    fixture.detectChanges();

    expect(fixture.nativeElement.querySelector('.hero h1')?.textContent).toContain('Histórias que');
    expect(
      fixture.nativeElement.querySelector('.footer-capivara img')?.getAttribute('alt'),
    ).toContain('capivara');
    expect(fixture.nativeElement.querySelector('.footer-capivara')?.textContent).toContain(
      'Boa sorte!',
    );
    expect(fixture.nativeElement.querySelector('.empty-state')?.textContent).not.toContain(
      'Carregando livros',
    );
  });

  it('opens the book details and image gallery from the catalog', async () => {
    const fixture = TestBed.createComponent(App);
    fixture.detectChanges();
    http
      .expectOne(
        (request) =>
          request.url === 'http://localhost:8000/api/books' && request.params.get('page') === '1',
      )
      .flush([
        {
          id_livro: 1,
          nome: 'Livro aberto',
          descricao: 'Uma descrição completa para o leitor.',
          disponivel: true,
          id_usuario: 4,
          criado_em: '2026-12-08T00:00:00',
          atualizado_em: '2026-12-08T00:00:00',
          autor: { id_usuario: 4, nome: 'Autora Exemplo' },
          imagens: [
            { id_imagem_livro: 1, caminho: '/media/1.png', ordem: 1 },
            { id_imagem_livro: 2, caminho: '/media/2.png', ordem: 2 },
            { id_imagem_livro: 3, caminho: '/media/3.png', ordem: 3 },
          ],
        },
      ]);
    await fixture.whenStable();
    fixture.detectChanges();

    expect(fixture.nativeElement.querySelector('.book-meta button')?.textContent).toContain(
      'Ver detalhes',
    );
    const component = fixture.componentInstance;
    component.loginDraft = { identificador: 'reader', senha: 'reader-password' };
    component.login();
    http.expectOne('http://localhost:8000/api/auth/login').flush({
      access_token: 'reader-token',
      token_type: 'bearer',
      usuario: {
        id_usuario: 10,
        nome: 'Leitor de Teste',
        email: 'reader@example.com',
        login: 'reader',
        perfil: 'LEITOR',
        ativo: true,
      },
    });
    http.expectOne('http://localhost:8000/api/favorites').flush([]);
    await fixture.whenStable();
    fixture.detectChanges();
    expect(fixture.nativeElement.querySelector('.book-meta button')?.textContent).toContain(
      'Quero ler',
    );
    fixture.nativeElement.querySelector('.book-title-button').click();
    fixture.detectChanges();

    expect(fixture.nativeElement.querySelector('#book-detail-title')?.textContent).toContain(
      'Livro aberto',
    );
    expect(fixture.nativeElement.querySelectorAll('.book-detail-thumbnails button').length).toBe(3);
    expect(fixture.nativeElement.querySelector('.book-detail-copy p')?.textContent).toContain(
      'descrição completa',
    );
    expect(fixture.nativeElement.querySelector('.book-detail-copy .button')?.textContent).toContain(
      'Salvar nos favoritos',
    );
  });
});
