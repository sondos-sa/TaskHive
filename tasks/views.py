from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.shortcuts import render, redirect, get_object_or_404
from .ai_utils import generate_risk_assessment

from .forms import RegisterForm, TaskForm, BidForm
from .models import Task, Bid


def register(request):
    if request.method == 'POST':
        form = RegisterForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)   
            return redirect('home')
    else:
        form = RegisterForm()
    return render(request, 'registration/register.html', {'form': form})
def home(request):
    tasks = Task.objects.filter(status='Open')
    return render(request, 'tasks/home.html', {'tasks': tasks})
@login_required
def post_task(request):
    if request.method == 'POST':
        form = TaskForm(request.POST)
        if form.is_valid():
            task = form.save(commit=False)
            task.created_by = request.user
            task.save()
            
            task.ai_risk_assessment = generate_risk_assessment(task.title, task.description)
            task.save()
            messages.success(request, "Your task has been posted!")
            return redirect('task_detail', pk=task.pk)
    else:
        form = TaskForm()

    return render(request, 'tasks/task_form.html', {'form': form})
def task_detail(request, pk):
    task = get_object_or_404(Task, pk=pk)
    user_has_bid = False
    if request.user.is_authenticated:
        user_has_bid = task.bids.filter(freelancer=request.user).exists()

    context = {
        'task': task,
        'user_has_bid': user_has_bid,
        'is_owner': request.user == task.created_by,
    }
    return render(request, 'tasks/task_detail.html', context)
@login_required
def place_bid(request, pk):
    task = get_object_or_404(Task, pk=pk)

    if task.created_by == request.user:
        messages.error(request, "You can't bid on your own task.")
        return redirect('task_detail', pk=pk)

    if task.status != 'Open':
        messages.error(request, "This task is no longer open for bidding.")
        return redirect('task_detail', pk=pk)

    if request.method == 'POST':
        form = BidForm(request.POST)
        if form.is_valid():
            bid = form.save(commit=False)
            bid.task = task
            bid.freelancer = request.user
            bid.save()
            messages.success(request, "Your bid has been submitted!")
            return redirect('task_detail', pk=pk)
    else:
        form = BidForm()

    return render(request, 'tasks/bid_form.html', {'form': form, 'task': task})
@login_required
def task_bids(request, pk):
    task = get_object_or_404(Task, pk=pk)

    if task.created_by != request.user:
        messages.error(request, "You are not allowed to view bids on this task.")
        return redirect('task_detail', pk=pk)

    bids = task.bids.all()
    return render(request, 'tasks/task_bids.html', {'task': task, 'bids': bids})
@login_required
def choose_winner(request, pk, bid_id):
    task = get_object_or_404(Task, pk=pk)
    winning_bid = get_object_or_404(Bid, pk=bid_id, task=task)

    if task.created_by != request.user:
        messages.error(request, "You are not allowed to do that.")
        return redirect('task_detail', pk=pk)

    task.status = 'Assigned'
    task.assigned_to = winning_bid.freelancer
    task.save()

    messages.success(request, f"{winning_bid.freelancer.username} has been assigned!")
    return redirect('task_detail', pk=pk)