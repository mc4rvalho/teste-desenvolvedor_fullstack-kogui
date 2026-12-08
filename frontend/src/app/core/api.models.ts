export type UserProfile = 'LEITOR' | 'ESCRITOR' | 'BACKOFFICE';

export interface User {
  id_usuario: number;
  nome: string;
  email: string;
  login: string;
  perfil: UserProfile;
  ativo: boolean;
}

export interface BookImage {
  id_imagem_livro: number;
  caminho: string;
  ordem: number;
}

export interface Book {
  id_livro: number;
  nome: string;
  descricao: string;
  disponivel: boolean;
  id_usuario: number;
  criado_em: string;
  atualizado_em: string;
  autor: { id_usuario: number; nome: string };
  imagens: BookImage[];
}

export interface AuthResponse {
  access_token: string;
  token_type: string;
  usuario: User;
}

export interface AutocompleteSuggestions {
  titulos: string[];
  autores: string[];
}
