import { HttpClient, HttpParams } from '@angular/common/http';
import { Injectable } from '@angular/core';
import { Observable, of, tap } from 'rxjs';

import {
  AuthResponse,
  AutocompleteSuggestions,
  Book,
  User,
} from './api.models';
import { environment } from '../../environments/environment';

const API_URL = `${environment.apiUrl}/api`;
const TOKEN_KEY = 'kogui_access_token';
const USER_KEY = 'kogui_user';

@Injectable({ providedIn: 'root' })
export class ApiService {
  constructor(private readonly http: HttpClient) {}

  get currentUser(): User | null {
    const saved = localStorage.getItem(USER_KEY);
    return saved ? (JSON.parse(saved) as User) : null;
  }

  get token(): string | null {
    return localStorage.getItem(TOKEN_KEY);
  }

  login(identificador: string, senha: string): Observable<AuthResponse> {
    return this.http
      .post<AuthResponse>(`${API_URL}/auth/login`, { identificador, senha })
      .pipe(tap((response) => this.saveSession(response)));
  }

  registerReader(payload: {
    nome: string;
    email: string;
    login: string;
    senha: string;
  }): Observable<User> {
    return this.http.post<User>(`${API_URL}/auth/register`, payload);
  }

  logout(): void {
    localStorage.removeItem(TOKEN_KEY);
    localStorage.removeItem(USER_KEY);
  }

  listBooks(options: { q?: string; author?: string; page?: number } = {}): Observable<Book[]> {
    let params = new HttpParams();
    if (options.q) params = params.set('q', options.q);
    if (options.author) params = params.set('author', options.author);
    if (options.page) params = params.set('page', options.page);
    return this.http.get<Book[]>(`${API_URL}/books`, { params });
  }

  autocomplete(q: string): Observable<AutocompleteSuggestions> {
    const term = q.trim();
    if (!term) return of({ titulos: [], autores: [] });
    return this.http.get<AutocompleteSuggestions>(`${API_URL}/books/autocomplete`, {
      params: { q: term },
    });
  }

  favorites(): Observable<Book[]> {
    return this.http.get<Book[]>(`${API_URL}/favorites`);
  }

  addFavorite(bookId: number): Observable<{ detail: string }> {
    return this.http.post<{ detail: string }>(`${API_URL}/favorites/${bookId}`, {});
  }

  removeFavorite(bookId: number): Observable<void> {
    return this.http.delete<void>(`${API_URL}/favorites/${bookId}`);
  }

  writerBooks(): Observable<Book[]> {
    return this.http.get<Book[]>(`${API_URL}/writer/books`);
  }

  createBook(form: FormData): Observable<Book> {
    return this.http.post<Book>(`${API_URL}/writer/books`, form);
  }

  updateWriterBook(bookId: number, form: FormData): Observable<Book> {
    return this.http.put<Book>(`${API_URL}/writer/books/${bookId}`, form);
  }

  setBookVisibility(bookId: number, disponivel: boolean): Observable<Book> {
    const form = new FormData();
    form.set('disponivel', String(disponivel));
    return this.http.patch<Book>(`${API_URL}/writer/books/${bookId}/visibility`, form);
  }

  createWriter(payload: {
    nome: string;
    email: string;
    login: string;
    senha: string;
  }): Observable<User> {
    return this.http.post<User>(`${API_URL}/backoffice/writers`, payload);
  }

  writers(): Observable<User[]> {
    return this.http.get<User[]>(`${API_URL}/backoffice/writers`);
  }

  allBooks(): Observable<Book[]> {
    return this.http.get<Book[]>(`${API_URL}/backoffice/books`);
  }

  updateAnyBook(bookId: number, form: FormData): Observable<Book> {
    return this.http.put<Book>(`${API_URL}/backoffice/books/${bookId}`, form);
  }

  private saveSession(response: AuthResponse): void {
    localStorage.setItem(TOKEN_KEY, response.access_token);
    localStorage.setItem(USER_KEY, JSON.stringify(response.usuario));
  }
}
