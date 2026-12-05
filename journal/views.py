import hashlib
import logging
from django.core.cache import cache
from django.db import connection
from django.http import HttpResponseForbidden
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.views.decorators.http import require_POST
from .models import Member, Entry
# A02 fix: uncomment the line below
# from django.contrib.auth.hashers import make_password, check_password

security_log = logging.getLogger('journal.security')


def current_member(request):
    mid = request.session.get('member_id')
    return Member.objects.filter(pk=mid).first() if mid else None


def register(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        if not username or len(password) < 8:
            messages.error(
                request, 'Enter a username and a password of at least 8 characters')
        elif Member.objects.filter(username=username).exists():
            messages.error(request, 'Username is already taken.')
        else:
            # A02 vulnerability: raw passwords stored and visible in db.sqlite3
            Member.objects.create(username=username, password=password)
            # A02 fix: replace the line above with with the line below
            # Member.objects.create(username=username, password=make_password(password))
            messages.success(request, 'Account created. Please log in.')
            return redirect('login')
    return render(request, 'journal/form.html', {'heading': 'Register', 'fields': ['username', 'password']})


def login_view(request):
    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        # A07 vulnerability: unlimited login attempts with no throttling
        # A07 fix: uncomment the 8 lines below (requires cache in settings)
        # import hashlib as _hashlib
        # ip = request.META.get('REMOTE_ADDR', 'unknown')
        # throttle_key = 'login:' + _hashlib.sha256((ip + ':' + username).encode()).hexdigest()
        # failures = cache.get(throttle_key, 0)
        # if failures >= 5:
        #     security_log.warning('login_throttled username=%r', username)
        #     messages.error(request, 'Too many attempts, you can retry in 15 minutes')
        #     return render(request, 'journal/form.html', {'heading':'Login','fields':['username','password']}, status=429)
        member = Member.objects.filter(username=username).first()

        valid = member is not None and member.password == password
        # A02 fix: replace the line above with the line below
        # valid = member is not None and check_password(password, member.password)
        if valid:
            # A07 fix: uncomment the line below, it resets throttling counter after successful login
            # cache.delete(throttle_key)
            request.session.flush()
            request.session['member_id'] = member.pk
            request.session['username'] = member.username
            return redirect('home')
        # A07 fix: uncomment the line below, it increments failed-attempt counter with a 15-minute expiry
        # cache.set(throttle_key, failures + 1, timeout=900)

        # A09 vulnerability: failures are not logged or alerted on
        # A09 fix: uncomment the 8 lines below
        # security_log.warning('login_failed username=%r', username)

        # log_key = 'security_failures:' + \
        #     hashlib.sha256(username.encode()).hexdigest()
        # log_failures = cache.get(log_key, 0) + 1
        # cache.set(log_key, log_failures, timeout=900)

        # if log_failures >= 5:
        #     security_log.error(
        #         'repeated_login_failures username=%r count=%d', username, log_failures)
        messages.error(request, 'Invalid credentials.')
    return render(request, 'journal/form.html', {'heading': 'Login', 'fields': ['username', 'password']})


@require_POST
def logout_view(request):
    request.session.flush()
    return redirect('login')


def home(request):
    member = current_member(request)
    if member is None:
        return redirect('login')
    return render(request, 'journal/home.html', {'member': member, 'entries': Entry.objects.filter(owner=member).order_by('-created_at')})


def new_entry(request):
    member = current_member(request)
    if member is None:
        return redirect('login')
    if request.method == 'POST':
        title = request.POST.get('title', '').strip()[:150]
        body = request.POST.get('body', '')
        if title:
            Entry.objects.create(owner=member, title=title, body=body)
            return redirect('home')
        messages.error(request, 'Title required.')
    return render(request, 'journal/entry_form.html', {'heading': 'New entry'})


def edit_entry(request, entry_id):
    member = current_member(request)
    if member is None:
        return redirect('login')
    # A01 vulnerability: any logged-in member can edit any entry by changing its ID
    entry = get_object_or_404(Entry, pk=entry_id)
    # A01 fix: replace the line above with the line below
    # entry = get_object_or_404(Entry, pk=entry_id, owner=member)
    if request.method == 'POST':
        entry.title = request.POST.get('title', '').strip()[:150]
        entry.body = request.POST.get('body', '')
        if entry.title:
            entry.save()
            return redirect('home')
        messages.error(request, 'Title required.')
    return render(request, 'journal/entry_form.html', {'heading': 'Edit entry', 'entry': entry})


@require_POST
def delete_entry(request, entry_id):
    member = current_member(request)
    if member is None:
        return redirect('login')
    # A01 vulnerability: same ownership bypass for deletion
    entry = get_object_or_404(Entry, pk=entry_id)
    # A01 fix: replace the line above with the line below
    # entry = get_object_or_404(Entry, pk=entry_id, owner=member)
    entry.delete()
    return redirect('home')


def search(request):
    member = current_member(request)
    if member is None:
        return redirect('login')
    term = request.GET.get('q', '')
    # A03 vulnerability: user input goes directly into the SQL query, making UNION injection possible
    sql = f"SELECT id, title, body FROM journal_entry WHERE owner_id = {member.pk} AND title LIKE '%{term}%'"
    # sql = 'SELECT id, title, body FROM journal_entry WHERE owner_id = %s AND title LIKE %s'
    # A03 fix: replace the sql line above and cursor.execute(sql) below
    with connection.cursor() as cursor:
        cursor.execute(sql)
        # cursor.execute(sql, [member.pk, '%' + term + '%'])
        rows = cursor.fetchall()
    return render(request, 'journal/search.html', {'term': term, 'rows': rows})
