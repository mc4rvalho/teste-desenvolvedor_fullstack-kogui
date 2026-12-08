import { HttpErrorResponse } from '@angular/common/http';
import { Component, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';

import { ApiService } from './core/api.service';
import { Book, User } from './core/api.models';

type View = 'catalog' | 'favorites' | 'workspace';

@Component({
  imports: [FormsModule],
  selector: 'app-root',
  styleUrl: './app.scss',
  templateUrl: './app.html',
})
export class App implements OnInit {
  user: User | null = null;
  books: Book[] = [];
  currentPage = 1;
  readonly pageSize = 12;
  hasNextPage = false;
  favoriteIds = new Set<number>();
  view: View = 'catalog';
  authMode: 'login' | 'register' = 'login';
  authOpen = false;
  query = '';
  authorFilter = '';
  suggestions: string[] = [];
  suggestionKind: 'title' | 'author' = 'title';
  message = '';
  isLoading = false;
  selectedImages: File[] = [];
  editImages: Record<number, File[]> = {};
  readerDraft = { nome: '', email: '', login: '', senha: '' };
  loginDraft = { identificador: '', senha: '' };
  bookDraft = { nome: '', descricao: '', disponivel: true };
  writerCreateDraft = { nome: '', email: '', login: '', senha: '' };
  writers: User[] = [];
  editDrafts: Record<number, { nome: string; descricao: string; disponivel: boolean }> = {};
  private searchTimer?: ReturnType<typeof setTimeout>;

  constructor(private readonly api: ApiService) {}

  ngOnInit(): void {
    this.user = this.api.currentUser;
    this.loadBooks();
    if (this.user?.perfil === 'LEITOR') this.loadFavoriteIds();
  }

  get isReader(): boolean {
    return this.user?.perfil === 'LEITOR';
  }

  get isWriter(): boolean {
    return this.user?.perfil === 'ESCRITOR';
  }

  get isBackoffice(): boolean {
    return this.user?.perfil === 'BACKOFFICE';
  }

  imageUrl(path: string | undefined): string {
    if (!path) return '/book-placeholder.svg';
    return path.startsWith('http') ? path : `http://localhost:8000${path}`;
  }

  loadBooks(): void {
    this.isLoading = true;
    this.api.listBooks({
      q: this.query || undefined,
      author: this.authorFilter || undefined,
      page: this.currentPage,
    }).subscribe({
      next: (books) => {
        this.books = books;
        this.hasNextPage = books.length === this.pageSize;
        this.isLoading = false;
      },
      error: (error: HttpErrorResponse) => this.fail(error),
    });
  }

  onSearchInput(): void {
    this.currentPage = 1;
    if (this.searchTimer) clearTimeout(this.searchTimer);
    if (!this.query.trim()) {
      this.suggestions = [];
      this.authorFilter = '';
      this.loadBooks();
      return;
    }
    this.searchTimer = setTimeout(() => {
      this.api.autocomplete(this.query.trim()).subscribe({
        next: (result) => {
          this.suggestions = this.suggestionKind === 'title' ? result.titulos : result.autores;
        },
        error: () => (this.suggestions = []),
      });
      this.authorFilter = '';
      this.api.listBooks({ q: this.query.trim(), page: this.currentPage }).subscribe({
        next: (books) => {
          this.books = books;
          this.hasNextPage = books.length === this.pageSize;
        },
        error: (error: HttpErrorResponse) => this.fail(error),
      });
    }, 220);
  }

  chooseSuggestion(value: string): void {
    this.currentPage = 1;
    this.suggestions = [];
    if (this.suggestionKind === 'author') {
      this.query = '';
      this.authorFilter = value;
    } else {
      this.query = value;
      this.authorFilter = '';
    }
    this.loadBooks();
  }

  toggleSuggestionKind(kind: 'title' | 'author'): void {
    this.suggestionKind = kind;
    this.suggestions = [];
    if (this.query.trim()) this.onSearchInput();
  }

  changeCatalogPage(page: number): void {
    if (page < 1 || (page > this.currentPage && !this.hasNextPage)) return;
    this.currentPage = page;
    this.loadBooks();
  }

  openLogin(): void {
    this.authMode = 'login';
    this.authOpen = true;
    this.message = '';
  }

  openRegistration(): void {
    this.authMode = 'register';
    this.authOpen = true;
    this.message = '';
  }

  closeAuth(): void {
    this.authOpen = false;
  }

  login(): void {
    this.api.login(this.loginDraft.identificador, this.loginDraft.senha).subscribe({
      next: (result) => {
        this.user = result.usuario;
        this.authOpen = false;
        this.loginDraft.senha = '';
        this.message = `Bem-vindo(a), ${result.usuario.nome}!`;
        if (this.isReader) this.loadFavoriteIds();
        if (this.isWriter || this.isBackoffice) this.openWorkspace();
      },
      error: (error: HttpErrorResponse) => this.fail(error),
    });
  }

  registerReader(): void {
    this.api.registerReader(this.readerDraft).subscribe({
      next: () => {
        this.loginDraft.identificador = this.readerDraft.login;
        this.readerDraft = { nome: '', email: '', login: '', senha: '' };
        this.authMode = 'login';
        this.message = 'Cadastro concluído. Entre com seu login e senha.';
      },
      error: (error: HttpErrorResponse) => this.fail(error),
    });
  }

  logout(): void {
    this.api.logout();
    this.user = null;
    this.view = 'catalog';
    this.favoriteIds.clear();
    this.message = 'Você saiu da sua conta.';
    this.loadBooks();
  }

  openFavorites(): void {
    if (!this.isReader) {
      this.message = 'Entre com uma conta de leitor para ver seus favoritos.';
      this.openLogin();
      return;
    }
    this.view = 'favorites';
    this.api.favorites().subscribe({
      next: (books) => {
        this.books = books;
        this.favoriteIds = new Set(books.map((book) => book.id_livro));
      },
      error: (error: HttpErrorResponse) => this.fail(error),
    });
  }

  toggleFavorite(book: Book): void {
    if (!this.isReader) {
      this.message = 'Entre como leitor para favoritar livros.';
      this.openLogin();
      return;
    }
    const removing = this.favoriteIds.has(book.id_livro);
    const updateView = () => {
      if (removing) this.favoriteIds.delete(book.id_livro);
      else this.favoriteIds.add(book.id_livro);
      this.favoriteIds = new Set(this.favoriteIds);
      if (this.view === 'favorites') {
        this.books = this.books.filter((item) => item.id_livro !== book.id_livro);
      }
      this.message = removing ? 'Livro removido dos favoritos.' : 'Livro adicionado aos favoritos.';
    };
    const onError = (error: HttpErrorResponse) => this.fail(error);
    if (removing) {
      this.api.removeFavorite(book.id_livro).subscribe({ next: updateView, error: onError });
    } else {
      this.api.addFavorite(book.id_livro).subscribe({ next: updateView, error: onError });
    }
  }

  openWorkspace(): void {
    this.view = 'workspace';
    if (this.isWriter) {
      this.api.writerBooks().subscribe({
        next: (books) => {
          this.books = books;
          this.prepareEdits(books);
        },
        error: (error: HttpErrorResponse) => this.fail(error),
      });
    } else if (this.isBackoffice) {
      this.refreshBackoffice();
    }
  }

  onImagesSelected(event: Event): void {
    const input = event.target as HTMLInputElement;
    this.selectedImages = Array.from(input.files ?? []);
  }

  onEditImagesSelected(bookId: number, event: Event): void {
    const input = event.target as HTMLInputElement;
    this.editImages[bookId] = Array.from(input.files ?? []);
  }

  createBook(): void {
    const form = new FormData();
    form.set('nome', this.bookDraft.nome);
    form.set('descricao', this.bookDraft.descricao);
    form.set('disponivel', String(this.bookDraft.disponivel));
    this.selectedImages.forEach((file) => form.append('imagens', file, file.name));
    this.api.createBook(form).subscribe({
      next: () => {
        this.bookDraft = { nome: '', descricao: '', disponivel: true };
        this.selectedImages = [];
        this.message = 'Livro publicado com sucesso.';
        this.openWorkspace();
      },
      error: (error: HttpErrorResponse) => this.fail(error),
    });
  }

  saveBook(book: Book): void {
    const draft = this.editDrafts[book.id_livro];
    const form = new FormData();
    form.set('nome', draft.nome);
    form.set('descricao', draft.descricao);
    form.set('disponivel', String(draft.disponivel));
    this.editImages[book.id_livro]?.forEach((file) => form.append('imagens', file, file.name));
    const request = this.isBackoffice
      ? this.api.updateAnyBook(book.id_livro, form)
      : this.api.updateWriterBook(book.id_livro, form);
    request.subscribe({
      next: () => {
        delete this.editImages[book.id_livro];
        this.message = 'Alterações salvas.';
        this.openWorkspace();
      },
      error: (error: HttpErrorResponse) => this.fail(error),
    });
  }

  toggleVisibility(book: Book): void {
    this.api.setBookVisibility(book.id_livro, !book.disponivel).subscribe({
      next: () => {
        this.message = book.disponivel ? 'Livro ocultado do catálogo.' : 'Livro disponível no catálogo.';
        this.openWorkspace();
      },
      error: (error: HttpErrorResponse) => this.fail(error),
    });
  }

  createWriter(): void {
    this.api.createWriter(this.writerCreateDraft).subscribe({
      next: () => {
        this.writerCreateDraft = { nome: '', email: '', login: '', senha: '' };
        this.message = 'Escritor cadastrado.';
        this.refreshBackoffice();
      },
      error: (error: HttpErrorResponse) => this.fail(error),
    });
  }

  refreshBackoffice(): void {
    this.api.allBooks().subscribe({
      next: (books) => {
        this.books = books;
        this.prepareEdits(books);
      },
      error: (error: HttpErrorResponse) => this.fail(error),
    });
    this.api.writers().subscribe({
      next: (writers) => (this.writers = writers),
      error: (error: HttpErrorResponse) => this.fail(error),
    });
  }

  private loadFavoriteIds(): void {
    this.api.favorites().subscribe({
      next: (books) => (this.favoriteIds = new Set(books.map((book) => book.id_livro))),
      error: () => {
        this.api.logout();
        this.user = null;
      },
    });
  }

  private prepareEdits(books: Book[]): void {
    this.editDrafts = Object.fromEntries(
      books.map((book) => [
        book.id_livro,
        { nome: book.nome, descricao: book.descricao, disponivel: book.disponivel },
      ]),
    );
  }

  private fail(error: HttpErrorResponse): void {
    const detail = error.error?.detail;
    if (typeof detail === 'string') {
      this.message = detail;
    } else if (Array.isArray(detail)) {
      this.message = detail.map((item: { msg?: string }) => item.msg ?? 'Dado inválido').join(' · ');
    } else {
      this.message = 'Não foi possível concluir a operação. Confira se a API está em execução.';
    }
    this.isLoading = false;
  }
}
