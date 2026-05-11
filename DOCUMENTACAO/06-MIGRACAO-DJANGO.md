# 🔄 Migração para Django (Guia Completo)

## 1. Por Que Migrar para Django?

### 1.1 Comparação: Flask vs Django

| Aspecto | Flask | Django |
|--------|-------|--------|
| **Tamanho** | Micro (~10KB) | Full-stack (~5MB) |
| **Setup** | Rápido | Mais demorado |
| **Aprendizado** | Fácil | Curva maior |
| **Admin Painel** | Manual | Automático |
| **ORM** | Opcional | Incluso |
| **Autenticação** | Básica | Completa |
| **Escalabilidade** | Limitada | Excelente |
| **Comunidade** | Grande | Gigante |
| **Ideais para** | MVP, Prototipo | Produção, Grande Escala |

### 1.2 Quando Migrar

✅ **Migre para Django se:**
- Projeto crescer muito
- Precisar de API REST
- Múltiplos desenvolvedores
- Sistema complexo de permissões
- Cache avançado
- Quer admin painel grátis

❌ **Fique em Flask se:**
- MVP simples
- Projeto pequeno
- Poucos desenvolvedores
- Prototipagem rápida

---

## 2. Setup Inicial Django

### 2.1 Criar Novo Projeto

```bash
# 1. Criar pasta
mkdir projeto-jota-django
cd projeto-jota-django

# 2. Ambiente virtual
python -m venv venv

# Windows
.\venv\Scripts\Activate.ps1

# Linux/Mac
source venv/bin/activate

# 3. Instalar Django
pip install Django==4.2.0 djangorestframework django-cors-headers
```

### 2.2 Criar Projeto Django

```bash
# Estrutura django-admin startproject config .
django-admin startproject config .

# Verificar
python manage.py --version
# Django 4.2.0
```

### 2.3 Estrutura Criada

```
projeto-jota-django/
├── venv/
├── config/                 # ← Configuração global
│   ├── __init__.py
│   ├── settings.py         # ← Configurações
│   ├── urls.py             # ← URLs principais
│   ├── asgi.py
│   └── wsgi.py
├── manage.py               # ← CLI do Django
└── db.sqlite3              # ← Banco (criado automaticamente)
```

---

## 3. Criar Apps Django

### 3.1 Criar App "estoque"

```bash
python manage.py startapp estoque

# Criar app "usuarios"
python manage.py startapp usuarios
```

### 3.2 Nova Estrutura

```
projeto-jota-django/
├── estoque/                # ← App de produtos
│   ├── migrations/
│   ├── __init__.py
│   ├── admin.py           # ← Admin painel
│   ├── apps.py
│   ├── models.py          # ← BD (ORM)
│   ├── views.py           # ← Controllers
│   ├── urls.py
│   └── tests.py
├── usuarios/               # ← App de users
│   ├── migrations/
│   ├── models.py
│   ├── views.py
│   └── ...
├── config/
└── manage.py
```

### 3.3 Registrar Apps

Editar `config/settings.py`:

```python
INSTALLED_APPS = [
    'django.contrib.admin',
    'django.contrib.auth',
    'django.contrib.contenttypes',
    'django.contrib.sessions',
    'django.contrib.messages',
    'django.contrib.staticfiles',
    
    # Suas apps
    'estoque',
    'usuarios',
    
    # Terceiros
    'rest_framework',
    'corsheaders',
]
```

---

## 4. Criar Models (Banco de Dados)

### 4.1 Definir Models no ORM

Editar `estoque/models.py`:

```python
from django.db import models
from django.contrib.auth.models import User

class Categoria(models.Model):
    nome = models.CharField(max_length=100, unique=True)
    descricao = models.TextField(blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural = "Categorias"
    
    def __str__(self):
        return self.nome

class Produto(models.Model):
    nome = models.CharField(max_length=255)
    codigo = models.CharField(max_length=50, unique=True)
    categoria = models.ForeignKey(Categoria, on_delete=models.SET_NULL, null=True, blank=True)
    quantidade = models.IntegerField(default=0)
    preco = models.DecimalField(max_digits=10, decimal_places=2, default=0.0)
    localizacao = models.CharField(max_length=100, blank=True)
    descricao = models.TextField(blank=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    atualizado_em = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name_plural = "Produtos"
        ordering = ['-criado_em']
    
    def __str__(self):
        return f"{self.nome} ({self.codigo})"

class Movimentacao(models.Model):
    TIPO_CHOICES = [
        ('entrada', 'Entrada'),
        ('saida', 'Saída'),
    ]
    
    produto = models.ForeignKey(Produto, on_delete=models.CASCADE)
    usuario = models.ForeignKey(User, on_delete=models.CASCADE)
    tipo = models.CharField(max_length=10, choices=TIPO_CHOICES)
    quantidade = models.IntegerField()
    observacao = models.TextField(blank=True)
    data = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural = "Movimentações"
        ordering = ['-data']
    
    def __str__(self):
        return f"{self.tipo.upper()} - {self.produto.nome} ({self.quantidade})"

class CodigoBarras(models.Model):
    hash = models.CharField(max_length=255, unique=True)
    produto = models.ForeignKey(Produto, on_delete=models.CASCADE)
    imagem = models.ImageField(upload_to='barcodes/')
    usuario = models.ForeignKey(User, on_delete=models.SET_NULL, null=True)
    criado_em = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name_plural = "Códigos de Barras"
    
    def __str__(self):
        return self.hash
```

### 4.2 Criar Migrações

```bash
# Detectar mudanças nos models
python manage.py makemigrations

# Ver SQL gerado
python manage.py sqlmigrate estoque 0001

# Aplicar migrações
python manage.py migrate

# Verificar
python manage.py dbshell
```

---

## 5. Admin Painel Automático

### 5.1 Registrar Models

Editar `estoque/admin.py`:

```python
from django.contrib import admin
from .models import Categoria, Produto, Movimentacao, CodigoBarras

@admin.register(Categoria)
class CategoriaAdmin(admin.ModelAdmin):
    list_display = ('nome', 'criado_em')
    search_fields = ('nome',)

@admin.register(Produto)
class ProdutoAdmin(admin.ModelAdmin):
    list_display = ('nome', 'codigo', 'categoria', 'quantidade', 'preco', 'criado_em')
    list_filter = ('categoria', 'criado_em')
    search_fields = ('nome', 'codigo')
    readonly_fields = ('criado_em', 'atualizado_em')
    
    fieldsets = (
        ('Informações Básicas', {
            'fields': ('nome', 'codigo', 'categoria', 'descricao')
        }),
        ('Estoque', {
            'fields': ('quantidade', 'localizacao')
        }),
        ('Preço', {
            'fields': ('preco',)
        }),
        ('Datas', {
            'fields': ('criado_em', 'atualizado_em'),
            'classes': ('collapse',)
        }),
    )

@admin.register(Movimentacao)
class MovimentacaoAdmin(admin.ModelAdmin):
    list_display = ('produto', 'tipo', 'quantidade', 'usuario', 'data')
    list_filter = ('tipo', 'data')
    search_fields = ('produto__nome',)
    readonly_fields = ('data',)

@admin.register(CodigoBarras)
class CodigoBarrasAdmin(admin.ModelAdmin):
    list_display = ('hash', 'produto', 'usuario', 'criado_em')
    search_fields = ('hash', 'produto__nome')
    readonly_fields = ('criado_em',)
```

### 5.2 Criar Super User

```bash
python manage.py createsuperuser

# Responda:
# Username: admin
# Email: admin@example.com
# Password: admin123
```

### 5.3 Acessar Admin

```bash
# Iniciar servidor
python manage.py runserver

# Acesse
# http://localhost:8000/admin
# Login com admin / admin123
```

---

## 6. Criar Views (Controllers)

### 6.1 Class-Based Views

Editar `estoque/views.py`:

```python
from django.shortcuts import render, redirect, get_object_or_404
from django.views import View
from django.views.generic import ListView, DetailView, CreateView, UpdateView, DeleteView
from django.contrib.auth.decorators import login_required
from django.utils.decorators import method_decorator
from django.urls import reverse_lazy
from django.contrib import messages

from .models import Produto, Categoria, Movimentacao

@method_decorator(login_required, name='dispatch')
class ProdutoListView(ListView):
    model = Produto
    template_name = 'estoque/produto_list.html'
    context_object_name = 'produtos'
    paginate_by = 20
    
    def get_queryset(self):
        queryset = Produto.objects.all()
        categoria = self.request.GET.get('categoria')
        if categoria:
            queryset = queryset.filter(categoria__id=categoria)
        return queryset
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context['categorias'] = Categoria.objects.all()
        return context

@method_decorator(login_required, name='dispatch')
class ProdutoCreateView(CreateView):
    model = Produto
    template_name = 'estoque/produto_form.html'
    fields = ['nome', 'codigo', 'categoria', 'quantidade', 'preco', 'localizacao', 'descricao']
    success_url = reverse_lazy('produto_list')
    
    def form_valid(self, form):
        messages.success(self.request, 'Produto criado com sucesso!')
        return super().form_valid(form)

@method_decorator(login_required, name='dispatch')
class ProdutoUpdateView(UpdateView):
    model = Produto
    template_name = 'estoque/produto_form.html'
    fields = ['nome', 'codigo', 'categoria', 'quantidade', 'preco', 'localizacao', 'descricao']
    success_url = reverse_lazy('produto_list')

@method_decorator(login_required, name='dispatch')
class ProdutoDeleteView(DeleteView):
    model = Produto
    template_name = 'estoque/produto_confirm_delete.html'
    success_url = reverse_lazy('produto_list')
```

### 6.2 URLs

Criar `estoque/urls.py`:

```python
from django.urls import path
from . import views

urlpatterns = [
    path('', views.ProdutoListView.as_view(), name='produto_list'),
    path('novo/', views.ProdutoCreateView.as_view(), name='produto_create'),
    path('<int:pk>/editar/', views.ProdutoUpdateView.as_view(), name='produto_update'),
    path('<int:pk>/remover/', views.ProdutoDeleteView.as_view(), name='produto_delete'),
]
```

### 6.3 Incluir URLs Globais

Editar `config/urls.py`:

```python
from django.contrib import admin
from django.urls import path, include

urlpatterns = [
    path('admin/', admin.site.urls),
    path('produtos/', include('estoque.urls')),
    path('usuarios/', include('usuarios.urls')),
]
```

---

## 7. Criar Templates

### 7.1 Estrutura de Templates

```
projeto-jota-django/
├── templates/
│   ├── base.html               # ← Base
│   ├── estoque/
│   │   ├── produto_list.html
│   │   ├── produto_form.html
│   │   └── produto_confirm_delete.html
│   └── usuarios/
│       └── ...
```

### 7.2 Base Template

`templates/base.html`:

```html
<!DOCTYPE html>
<html lang="pt-BR">
<head>
    <meta charset="UTF-8">
    <title>{% block title %}Estoque{% endblock %}</title>
    <style>
        body { font-family: Arial; margin: 0; }
        header { background: #333; color: white; padding: 20px; }
        nav { display: flex; gap: 20px; }
        nav a { color: white; text-decoration: none; }
        .container { max-width: 1200px; margin: 20px auto; }
    </style>
</head>
<body>
    <header>
        <h1>Estoque</h1>
        <nav>
            <a href="{% url 'produto_list' %}">Produtos</a>
            <a href="{% url 'admin:index' %}">Admin</a>
        </nav>
    </header>
    
    <div class="container">
        {% if messages %}
            {% for message in messages %}
                <div class="alert alert-{{ message.tags }}">
                    {{ message }}
                </div>
            {% endfor %}
        {% endif %}
        
        {% block content %}{% endblock %}
    </div>
</body>
</html>
```

### 7.3 List Template

`templates/estoque/produto_list.html`:

```html
{% extends "base.html" %}

{% block title %}Produtos{% endblock %}

{% block content %}
    <h2>Produtos</h2>
    
    <a href="{% url 'produto_create' %}" class="btn btn-primary">
        + Novo Produto
    </a>
    
    <table border="1" cellpadding="10">
        <thead>
            <tr>
                <th>Nome</th>
                <th>Código</th>
                <th>Categoria</th>
                <th>Quantidade</th>
                <th>Preço</th>
                <th>Ações</th>
            </tr>
        </thead>
        <tbody>
            {% for produto in produtos %}
            <tr>
                <td>{{ produto.nome }}</td>
                <td>{{ produto.codigo }}</td>
                <td>{{ produto.categoria }}</td>
                <td>{{ produto.quantidade }}</td>
                <td>R$ {{ produto.preco }}</td>
                <td>
                    <a href="{% url 'produto_update' produto.pk %}">Editar</a>
                    <a href="{% url 'produto_delete' produto.pk %}">Remover</a>
                </td>
            </tr>
            {% endfor %}
        </tbody>
    </table>
    
    <!-- Paginação -->
    {% if page_obj.has_next %}
        <a href="?page=2">Próxima</a>
    {% endif %}
{% endblock %}
```

---

## 8. API REST com Django REST Framework

### 8.1 Criar Serializers

Criar `estoque/serializers.py`:

```python
from rest_framework import serializers
from .models import Produto, Categoria

class CategoriaSerializer(serializers.ModelSerializer):
    class Meta:
        model = Categoria
        fields = ['id', 'nome', 'descricao']

class ProdutoSerializer(serializers.ModelSerializer):
    categoria = CategoriaSerializer(read_only=True)
    
    class Meta:
        model = Produto
        fields = ['id', 'nome', 'codigo', 'categoria', 'quantidade', 'preco']
```

### 8.2 Criar ViewSets

Editar `estoque/views.py`:

```python
from rest_framework import viewsets, permissions
from rest_framework.decorators import action
from rest_framework.response import Response
from .serializers import ProdutoSerializer, CategoriaSerializer

class ProdutoViewSet(viewsets.ModelViewSet):
    queryset = Produto.objects.all()
    serializer_class = ProdutoSerializer
    permission_classes = [permissions.IsAuthenticated]
    
    @action(detail=False, methods=['get'])
    def baixo_estoque(self, request):
        """Produtos com quantidade baixa"""
        produtos = Produto.objects.filter(quantidade__lt=10)
        serializer = self.get_serializer(produtos, many=True)
        return Response(serializer.data)
```

### 8.3 Registrar URLs

Editar `config/urls.py`:

```python
from django.contrib import admin
from django.urls import path, include
from rest_framework.routers import DefaultRouter
from estoque.views import ProdutoViewSet

router = DefaultRouter()
router.register(r'produtos', ProdutoViewSet)

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include(router.urls)),
]
```

### 8.4 Testar API

```bash
# GET todos
curl http://localhost:8000/api/produtos/

# POST novo
curl -X POST http://localhost:8000/api/produtos/ \
  -H "Content-Type: application/json" \
  -d '{"nome":"Produto","codigo":"001","quantidade":10}'

# GET com filtro customizado
curl http://localhost:8000/api/produtos/baixo_estoque/
```

---

## 9. Autenticação e Permissões

### 9.1 Usar Auth Nativa do Django

```python
# Usuários
python manage.py createsuperuser

# Groups no admin
# - Admin
# - Gerente
# - Operador
```

### 9.2 Proteger Views

```python
from django.contrib.auth.decorators import login_required, permission_required

@login_required(login_url='login')
def minha_view(request):
    if not request.user.is_staff:
        return HttpForbidden("Acesso negado")
    ...

@permission_required('estoque.add_produto')
def criar_produto(request):
    ...
```

---

## 10. Migração de Dados

### 10.1 Exportar de Flask

```python
# Flask: Exportar SQLite para CSV
import sqlite3
import pandas as pd

conn = sqlite3.connect('main.py/instance/estoque.db')
df = pd.read_sql('SELECT * FROM produtos', conn)
df.to_csv('produtos.csv', index=False)
```

### 10.2 Importar em Django

```python
# Django: Criar management command
# estoque/management/commands/importar_produtos.py

from django.core.management.base import BaseCommand
import csv
from estoque.models import Produto

class Command(BaseCommand):
    def add_arguments(self, parser):
        parser.add_argument('arquivo', type=str)
    
    def handle(self, *args, **options):
        with open(options['arquivo']) as f:
            reader = csv.DictReader(f)
            for row in reader:
                Produto.objects.create(
                    nome=row['nome'],
                    codigo=row['codigo'],
                    quantidade=int(row['quantidade']),
                    preco=float(row['preco'])
                )
        self.stdout.write("Importação completa!")

# Usar
python manage.py importar_produtos produtos.csv
```

---

## 11. Vantagens Após Migração

✅ **Admin Painel Grátis**
- CRUD automático
- Filtros avançados
- Ações customizadas

✅ **ORM Poderoso**
- Menos SQL
- Mais seguro
- Relacionamentos fáceis

✅ **Sistema de Permissões**
- Groups
- Permissions
- Decorators

✅ **Forms Automáticos**
- Validação
- Widgets
- CSRF protegido

✅ **Middleware**
- Cache
- CORS
- Compressão

✅ **Scalabilidade**
- Suporta grande volume
- Cache Redis
- Celery para tasks

---

## 12. Próximos Passos

1. ✅ Setup Django completo
2. ✅ Models criados
3. ✅ Admin funcionando
4. 👉 Deploy em servidor
5. 👉 Adicionar Celery para tasks
6. 👉 Setup Redis para cache
7. 👉 CI/CD pipeline

---

**Flask é ótimo para começar. Django é ótimo para escalar!**
