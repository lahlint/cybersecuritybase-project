from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.models import User
from django.db import connection

from .models import Todo

@login_required
def index(request):
    tasks = Todo.objects.filter(owner=request.user)
    context = {'todos': tasks}
    return render(request, 'todo/index.html', context)

# VULNERABILITY 3: SQL injection
# - user input is inserted directly into an SQL query, which makes the application
# vulnerable to SQL injection and therefore to unintended changes in the database
# VULNERABILITY 5: CSRF
# - csrf_exempt-tag removes protection against csrf attacks by not requiring a csrf token
@csrf_exempt
@login_required
def addView(request):
    if request.method == 'POST':
        todo_item = request.POST.get('todo_item')
        owner_id = request.user.id
        query = f"INSERT INTO todo_todo (todo_item, done, owner_id) VALUES ('{todo_item}', 0, {owner_id});"
        connection.cursor().execute(query)
    return redirect('/')

# FIX 3 and FIX 5 (both fixes in the following version of addView)
# FIX 3: Instead of writing raw SQL queries, use djangos built in ORM models’ methods, 
# like in this case, Todo.objects.create() to add into the database. 
# FIX 5: remove csrf_exempt-tag
# @csrf_exempt # keep csrf_exempt-tag when testing fix 3 separately from fix 5
# @login_required
# def addView(request):
#     if request.method == 'POST':
#         todo_item = request.POST.get('todo_item')
#         Todo.objects.create(owner=request.user, todo_item=todo_item)
#     return redirect('/')


# VULNERABILITY 4: Identification and Authentication failure
# Login is not required and todo_id is transmitted as a URL path parameter
# making it possible for anyone to change todo items' done status without logging in.
def doneToggleView(request, todo_id):
    todo = Todo.objects.get(id=todo_id)
    todo.done = not todo.done
    todo.save()
    return redirect('/')

# FIX 4:
# -Login is required and todo_id is transmitted using POST-method because
# this function is used to make changes in the database and it is best practice
# to not use GET.
# -The user's identity is checked against the todo's owner when getting it from the database
# @login_required
# def doneToggleView(request):
#     if request.method == 'POST':
#         todo_id = request.POST.get('todo_id')
#         todo = Todo.objects.get(owner=request.user, id=todo_id)
#         todo.done = not todo.done
#         todo.save()
#     return redirect('/')

# VULNERABILITY 1: Broken access control
# -login is required but there are no checks for whether the user has 
# the right to delete the todo (as an owner of the todo)
# -todo_id is received as a URL path parameter so anyone logged in 
# to the application can delete any todo by editing the url
@login_required
def deleteView(request, todo_id):
    todo = Todo.objects.get(id=todo_id)
    todo.delete()
    return redirect('/')

# FIX 1:
# - require POST-method so todo_id is received in the request body
# (best practice when changes are made to the database)
# - more importantly, check the user and todo owner match
# @login_required
# def deleteView(request):
#     if request.method == "POST":
#         todo_id = request.POST.get('todo_id')
#         todo = Todo.objects.get(owner=request.user, id=todo_id)
#         todo.delete()
#     return redirect('/')