import { HttpErrorResponse } from '@angular/common/http';
import { ChangeDetectorRef, Component, OnDestroy, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';

import { ApiService } from './core/api.service';
import { Book, User } from './core/api.models';
import { environment } from '../environments/environment';

type View = 'catalog' | 'favorites' | 'workspace';

@Component({
  imports: [FormsModule],
  selector: 'app-root',
  styleUrl: './app.scss',
  templateUrl: './app.html',
})
export class App implements OnInit, OnDestroy {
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
  selectedImagePreviews: string[] = [];
  editImages: Record<number, File[]> = {};
  editImagePreviews: Record<number, string[]> = {};
  imagesToRemove: Record<number, number[]> = {};
  selectedBook: Book | null = null;
  selectedBookImageIndex = 0;
  readerDraft = { nome: '', email: '', login: '', senha: '' };
  loginDraft = { identificador: '', senha: '' };
  bookDraft = { nome: '', descricao: '', disponivel: true };
  writerCreateDraft = { nome: '', email: '', login: '', senha: '' };
  writers: User[] = [];
  editDrafts: Record<number, { nome: string; descricao: string; disponivel: boolean }> = {};
  private searchTimer?: ReturnType<typeof setTimeout>;
  private focusReturnTarget: HTMLElement | null = null;

  constructor(
    private readonly api: ApiService,
    private readonly changeDetector: ChangeDetectorRef,
  ) {}

  ngOnInit(): void {
    this.user = this.api.currentUser;
    this.loadBooks();
    if (this.user?.perfil === 'LEITOR') this.loadFavoriteIds();
  }

  ngOnDestroy(): void {
    if (this.searchTimer) clearTimeout(this.searchTimer);
    this.selectedImagePreviews.forEach((url) => URL.revokeObjectURL(url));
    Object.values(this.editImagePreviews)
      .flat()
      .forEach((url) => URL.revokeObjectURL(url));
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
    return path.startsWith('http') ? path : `${environment.apiUrl}${path}`;
  }

  loadBooks(): void {
    this.message = '';
    this.isLoading = true;
    this.api
      .listBooks({
        q: this.query.trim() || undefined,
        author: this.authorFilter.trim() || undefined,
        page: this.currentPage,
      })
      .subscribe({
        next: (books) => {
          this.books = books;
          this.hasNextPage = books.length === this.pageSize;
          this.isLoading = false;
          this.refreshView();
        },
        error: (error: HttpErrorResponse) => this.fail(error),
      });
  }

  onSearchInput(): void {
    this.currentPage = 1;
    this.message = '';
    if (this.searchTimer) clearTimeout(this.searchTimer);
    if (!this.query.trim()) {
      this.suggestions = [];
      this.authorFilter = '';
      this.loadBooks();
      return;
    }
    this.searchTimer = setTimeout(() => {
      const term = this.query.trim();
      this.api.autocomplete(term).subscribe({
        next: (result) => {
          this.suggestions = this.suggestionKind === 'title' ? result.titulos : result.autores;
          this.refreshView();
        },
        error: () => {
          this.suggestions = [];
          this.refreshView();
        },
      });
      const filters =
        this.suggestionKind === 'author'
          ? { author: term, page: this.currentPage }
          : { q: term, page: this.currentPage };
      this.api.listBooks(filters).subscribe({
        next: (books) => {
          this.books = books;
          this.hasNextPage = books.length === this.pageSize;
          this.refreshView();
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

  searchCatalog(): void {
    this.currentPage = 1;
    this.suggestions = [];
    if (this.suggestionKind === 'author' && this.query.trim()) {
      this.authorFilter = this.query.trim();
      this.query = '';
    } else {
      this.query = this.query.trim();
      this.authorFilter = '';
    }
    this.loadBooks();
  }

  clearSearch(): void {
    this.query = '';
    this.authorFilter = '';
    this.suggestions = [];
    this.message = '';
    this.currentPage = 1;
    this.loadBooks();
  }

  openBookDetails(book: Book): void {
    this.rememberFocus();
    this.selectedBook = book;
    this.selectedBookImageIndex = 0;
    setTimeout(() =>
      document.querySelector<HTMLElement>('.book-detail-modal .modal-close')?.focus(),
    );
  }

  closeBookDetails(): void {
    this.selectedBook = null;
    this.restoreFocus();
  }

  goHome(): void {
    this.view = 'catalog';
    this.clearSearch();
  }

  changeDetailImage(step: number): void {
    if (!this.selectedBook?.imagens.length) return;
    const count = this.selectedBook.imagens.length;
    this.selectedBookImageIndex = (this.selectedBookImageIndex + step + count) % count;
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
    this.rememberFocus();
    this.authMode = 'login';
    this.authOpen = true;
    this.message = '';
    setTimeout(() => document.querySelector<HTMLElement>('.auth-modal input')?.focus());
  }

  openRegistration(): void {
    this.rememberFocus();
    this.authMode = 'register';
    this.authOpen = true;
    this.message = '';
    setTimeout(() => document.querySelector<HTMLElement>('.auth-modal input')?.focus());
  }

  closeAuth(): void {
    this.authOpen = false;
    this.restoreFocus();
  }

  onDialogKeydown(event: KeyboardEvent, dialog: 'auth' | 'book'): void {
    if (event.key === 'Escape') {
      event.preventDefault();
      if (dialog === 'auth') this.closeAuth();
      else this.closeBookDetails();
      return;
    }
    if (event.key !== 'Tab') return;

    const container = event.currentTarget as HTMLElement;
    const focusable = Array.from(
      container.querySelectorAll<HTMLElement>(
        'a[href], button:not(:disabled), input:not(:disabled), textarea:not(:disabled), select:not(:disabled), [tabindex]:not([tabindex="-1"])',
      ),
    ).filter((element) => element.offsetParent !== null);
    if (!focusable.length) {
      event.preventDefault();
      container.focus();
      return;
    }

    const first = focusable[0];
    const last = focusable[focusable.length - 1];
    if (event.shiftKey && document.activeElement === first) {
      event.preventDefault();
      last.focus();
    } else if (!event.shiftKey && document.activeElement === last) {
      event.preventDefault();
      first.focus();
    }
  }

  private rememberFocus(): void {
    this.focusReturnTarget =
      document.activeElement instanceof HTMLElement ? document.activeElement : null;
  }

  private restoreFocus(): void {
    const target = this.focusReturnTarget;
    this.focusReturnTarget = null;
    setTimeout(() => {
      if (target?.isConnected) target.focus();
      else document.querySelector<HTMLElement>('main')?.focus();
    });
  }

  login(): void {
    this.api.login(this.loginDraft.identificador, this.loginDraft.senha).subscribe({
      next: (result) => {
        this.user = result.usuario;
        this.closeAuth();
        this.loginDraft.senha = '';
        this.message = `Bem-vindo(a), ${result.usuario.nome}!`;
        if (this.isReader) this.loadFavoriteIds();
        if (this.isWriter || this.isBackoffice) this.openWorkspace();
        this.refreshView();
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
        this.refreshView();
      },
      error: (error: HttpErrorResponse) => this.fail(error),
    });
  }

  logout(): void {
    this.api.logout();
    this.user = null;
    this.view = 'catalog';
    this.favoriteIds.clear();
    this.loadBooks();
    this.message = 'Você saiu da sua conta.';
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
        this.refreshView();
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
      this.refreshView();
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
          this.refreshView();
        },
        error: (error: HttpErrorResponse) => this.fail(error),
      });
    } else if (this.isBackoffice) {
      this.refreshBackoffice();
    }
  }

  onImagesSelected(event: Event): void {
    const input = event.target as HTMLInputElement;
    const files = Array.from(input.files ?? []);
    this.selectedImages = [...this.selectedImages, ...files];
    this.selectedImagePreviews.push(...files.map((file) => URL.createObjectURL(file)));
    input.value = '';
  }

  removeSelectedImage(index: number): void {
    URL.revokeObjectURL(this.selectedImagePreviews[index]);
    this.selectedImages.splice(index, 1);
    this.selectedImagePreviews.splice(index, 1);
  }

  onEditImagesSelected(bookId: number, event: Event): void {
    const input = event.target as HTMLInputElement;
    const files = Array.from(input.files ?? []);
    this.editImages[bookId] = [...(this.editImages[bookId] ?? []), ...files];
    this.editImagePreviews[bookId] = [
      ...(this.editImagePreviews[bookId] ?? []),
      ...files.map((file) => URL.createObjectURL(file)),
    ];
    input.value = '';
  }

  removeEditImage(bookId: number, index: number): void {
    URL.revokeObjectURL(this.editImagePreviews[bookId][index]);
    this.editImages[bookId].splice(index, 1);
    this.editImagePreviews[bookId].splice(index, 1);
  }

  toggleExistingImageRemoval(bookId: number, imageId: number): void {
    const removals = this.imagesToRemove[bookId] ?? [];
    this.imagesToRemove[bookId] = removals.includes(imageId)
      ? removals.filter((id) => id !== imageId)
      : [...removals, imageId];
  }

  createBook(): void {
    if (this.selectedImages.length < 3) {
      this.message = 'Adicione pelo menos 3 imagens. Você pode selecioná-las uma por vez.';
      return;
    }
    const form = new FormData();
    form.set('nome', this.bookDraft.nome);
    form.set('descricao', this.bookDraft.descricao);
    form.set('disponivel', String(this.bookDraft.disponivel));
    this.selectedImages.forEach((file) => form.append('imagens', file, file.name));
    this.api.createBook(form).subscribe({
      next: () => {
        this.bookDraft = { nome: '', descricao: '', disponivel: true };
        this.selectedImagePreviews.forEach((url) => URL.revokeObjectURL(url));
        this.selectedImages = [];
        this.selectedImagePreviews = [];
        this.message = 'Livro publicado com sucesso.';
        this.openWorkspace();
        this.refreshView();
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
    (this.imagesToRemove[book.id_livro] ?? []).forEach((id) =>
      form.append('remover_imagem_ids', String(id)),
    );
    const request = this.isBackoffice
      ? this.api.updateAnyBook(book.id_livro, form)
      : this.api.updateWriterBook(book.id_livro, form);
    request.subscribe({
      next: () => {
        this.clearEditImageChanges(book.id_livro);
        this.message = 'Alterações salvas.';
        this.openWorkspace();
        this.refreshView();
      },
      error: (error: HttpErrorResponse) => this.fail(error),
    });
  }

  private clearEditImageChanges(bookId: number): void {
    (this.editImagePreviews[bookId] ?? []).forEach((url) => URL.revokeObjectURL(url));
    delete this.editImagePreviews[bookId];
    delete this.editImages[bookId];
    delete this.imagesToRemove[bookId];
  }

  toggleVisibility(book: Book): void {
    this.api.setBookVisibility(book.id_livro, !book.disponivel).subscribe({
      next: () => {
        this.message = book.disponivel
          ? 'Livro ocultado do catálogo.'
          : 'Livro disponível no catálogo.';
        this.openWorkspace();
        this.refreshView();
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
        this.refreshView();
      },
      error: (error: HttpErrorResponse) => this.fail(error),
    });
  }

  refreshBackoffice(): void {
    this.api.allBooks().subscribe({
      next: (books) => {
        this.books = books;
        this.prepareEdits(books);
        this.refreshView();
      },
      error: (error: HttpErrorResponse) => this.fail(error),
    });
    this.api.writers().subscribe({
      next: (writers) => {
        this.writers = writers;
        this.refreshView();
      },
      error: (error: HttpErrorResponse) => this.fail(error),
    });
  }

  private loadFavoriteIds(): void {
    this.api.favorites().subscribe({
      next: (books) => {
        this.favoriteIds = new Set(books.map((book) => book.id_livro));
        this.refreshView();
      },
      error: () => {
        this.api.logout();
        this.user = null;
        this.refreshView();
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
      this.message = detail
        .map((item: { msg?: string }) => item.msg ?? 'Dado inválido')
        .join(' · ');
    } else {
      this.message = 'Não foi possível concluir a operação. Confira se a API está em execução.';
    }
    this.isLoading = false;
    this.refreshView();
  }

  private refreshView(): void {
    this.changeDetector.markForCheck();
  }
}
