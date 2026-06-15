from django.shortcuts import render, redirect
from django.http import HttpResponse
from datetime import datetime, date
from .models import Cadastro

def cadastro(request):
    if request.method == 'POST':
        nome = request.POST.get('nome', '').strip()
        email = request.POST.get('email', '').strip()
        data_nascimento_str = request.POST.get('data_nascimento', '')
        
        # Validação do nome (mínimo 3 caracteres)
        if len(nome) < 3:
            return render(request, 'cadastro.html', {
                'erro': 'Nome deve ter pelo menos 3 caracteres.',
                'nome': nome,
                'email': email,
                'data_nascimento': data_nascimento_str
            })
        
        # Validação do email (deve conter @)
        if '@' not in email:
            return render(request, 'cadastro.html', {
                'erro': 'Email deve conter o símbolo "@".',
                'nome': nome,
                'email': email,
                'data_nascimento': data_nascimento_str
            })
        
        # Validação da data de nascimento e idade
        try:
            data_nascimento = datetime.strptime(data_nascimento_str, '%Y-%m-%d').date()
            hoje = date.today()
            idade = hoje.year - data_nascimento.year - ((hoje.month, hoje.day) < (data_nascimento.month, data_nascimento.day))
            
            if idade < 18:
                return render(request, 'cadastro.html', {
                    'erro': 'Você deve ter 18 anos ou mais para se cadastrar.',
                    'nome': nome,
                    'email': email,
                    'data_nascimento': data_nascimento_str
                })
        except ValueError:
            return render(request, 'cadastro.html', {
                'erro': 'Data de nascimento inválida.',
                'nome': nome,
                'email': email,
                'data_nascimento': data_nascimento_str
            })
        
        # Se passou em todas as validações, salvar na sessão e redirecionar para sucesso
        cadastro_obj = Cadastro.objects.create(
            nome=nome,
            email=email,
            data_nascimento=data_nascimento
        )
        
        request.session['cadastro_id'] = cadastro_obj.id
        return redirect('sucesso')
    
    return render(request, 'cadastro.html')

def sucesso(request):
    cadastro_id = request.session.get('cadastro_id')
    
    if not cadastro_id:
        return redirect('cadastro')
    
    try:
        cadastro_obj = Cadastro.objects.get(id=cadastro_id)
        hoje = date.today()
        idade = hoje.year - cadastro_obj.data_nascimento.year - ((hoje.month, hoje.day) < (cadastro_obj.data_nascimento.month, cadastro_obj.data_nascimento.day))
        
        return render(request, 'sucesso.html', {
            'nome': cadastro_obj.nome,
            'email': cadastro_obj.email,
            'idade': idade
        })
    except Cadastro.DoesNotExist:
        return redirect('cadastro')
