# Frontend Angular

Aplicação Angular standalone para a Plataforma de Publicação de Livros.

## Executar localmente

Requer Node.js compatível com a versão atual do Angular e a API FastAPI em `http://localhost:8000`. No PowerShell, use `npm.cmd` caso a política de execução bloqueie `npm.ps1`.

```powershell
cd frontend
npm.cmd install
npm.cmd start
```

A interface fica em `http://localhost:4200`. O cliente HTTP usa a API em `http://localhost:8000/api`.
