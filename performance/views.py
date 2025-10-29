# performance/views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_POST
from django.http import HttpResponseForbidden
from django.utils import timezone
from .forms import PeerNominationForm, PeerEvaluationForm
from .models import PerformanceCycle, Goal, Evaluation, PeerNomination, PeerEvaluation
from django.contrib import messages
from personnel.models import Employee

@login_required
def performance_dashboard(request, pk=None):
    """
    Panel de desempeño.
    - Si no se pasa PK, muestra el del usuario logueado.
    - Si se pasa PK, muestra el de ese empleado (con permisos).
    """

    # --- LÓGICA PARA DETERMINAR QUÉ EMPLEADO VER ---
    if pk:  # Si se pide ver a un empleado específico (ej. desde el manager_dashboard)
        # CORRECCIÓN 1: 'Employee' ya es reconocido por get_object_or_404
        employee_to_view = get_object_or_404(Employee, pk=pk)

        # Seguridad: Solo RRHH o el manager directo pueden ver este perfil de desempeño.
        # Primero comprobamos si el que mira es un empleado con perfil.
        is_manager_of_employee = False
        if hasattr(request.user, 'employee'):
            is_manager_of_employee = request.user.employee == employee_to_view.manager

        if not (request.user.is_staff or is_manager_of_employee):
            raise HttpResponseForbidden("No tienes permiso para ver este panel de desempeño.")

        # El 'employee' para el resto de la vista será el del perfil solicitado.
        employee = employee_to_view

    else:  # Si no se pide a nadie, muestra el del usuario logueado.
        # Mantenemos tu protección original para superusuarios.
        if not hasattr(request.user, 'employee'):
            messages.info(request, "El panel de desempeño es para usuarios con perfil de empleado.")
            return redirect('home')
        employee = request.user.employee

    # --- EL RESTO DE LA LÓGICA ---
    active_cycle = PerformanceCycle.objects.filter(status=PerformanceCycle.StatusType.ACTIVE).first()
    if not active_cycle:
        # En tu corrección, esta línea no cambió, pero se mantiene la lógica de no haber ciclo activo.
        return render(request, 'performance/no_active_cycle.html')

    evaluation, _ = Evaluation.objects.get_or_create(employee=employee, cycle=active_cycle)
    goals = Goal.objects.filter(employee=employee, cycle=active_cycle)

    peer_feedback = []
    # CORRECCIÓN 2: Se cambia 'DEG_30' a 'DEG_360'
    if evaluation.cycle.cycle_type == PerformanceCycle.CycleType.DEG_360:
        peer_feedback = PeerEvaluation.objects.filter(
            nomination__evaluation=evaluation,
        ).select_related('nomination__nominated_peer__user')

    context = {
        'employee': employee,
        'cycle': active_cycle,
        'evaluation': evaluation,
        'goals': goals,
        'peer_feedback': peer_feedback,
    }
    return render(request, 'performance/performance_dashboard.html', context)

@login_required
@require_POST
def submit_self_evaluation(request, evaluation_pk):
    """Guarda los comentarios de la auto-evaluación."""
    evaluation = get_object_or_404(Evaluation, pk=evaluation_pk, employee=request.user.employee)
    if evaluation.status != Evaluation.StatusType.PENDING_SELF:
        return HttpResponseForbidden("Esta evaluación no está abierta para auto-evaluación.")

    evaluation.self_evaluation_comments = request.POST.get('self_evaluation_comments', '')
    evaluation.status = Evaluation.StatusType.PENDING_MANAGER
    evaluation.submitted_at = timezone.now()
    evaluation.save()

    return redirect('performance_dashboard')


@login_required
def nominate_peers(request, evaluation_pk):
    evaluation = get_object_or_404(Evaluation, pk=evaluation_pk, employee=request.user.employee)

    # Seguridad: solo se puede nominar en ciclos 360° activos
    if evaluation.cycle.cycle_type != PerformanceCycle.CycleType.DEG_360 or \
            evaluation.cycle.status != PerformanceCycle.StatusType.ACTIVE:
        messages.error(request, "La nominación de pares no está activa para este ciclo.")
        return redirect('performance_dashboard')

    if request.method == 'POST':
        form = PeerNominationForm(request.POST, employee=request.user.employee)
        if form.is_valid():
            nominated_peers = form.cleaned_data['peers']
            for peer in nominated_peers:
                # get_or_create evita duplicados si el usuario reenvía el formulario
                PeerNomination.objects.get_or_create(
                    evaluation=evaluation,
                    nominated_peer=peer
                )
            messages.success(request, "Tus nominaciones han sido enviadas para aprobación del manager.")
            return redirect('performance_dashboard')
    else:
        form = PeerNominationForm(employee=request.user.employee)

    return render(request, 'performance/nominate_peers_form.html', {'form': form, 'evaluation': evaluation})


@login_required
@require_POST
def process_peer_nomination(request, nomination_pk, action):
    nomination = get_object_or_404(PeerNomination, pk=nomination_pk)
    manager = request.user.employee

    # Seguridad: Solo el manager del empleado evaluado puede aprobar
    if nomination.evaluation.employee.manager != manager:
        return HttpResponseForbidden("No tienes permiso para esta acción.")

    if action == 'approve':
        nomination.status = PeerNomination.StatusType.APPROVED
    elif action == 'reject':
        nomination.status = PeerNomination.StatusType.REJECTED

    nomination.save()

    # Devolvemos el parcial HTMX actualizado
    return render(request, 'performance/partials/nomination_row_manager.html', {'nomination': nomination})


@login_required
def complete_peer_evaluation(request, nomination_pk):
    # Mantenemos la consulta original para asegurar permisos:
    # 1. Que la nominación exista (pk=nomination_pk).
    # 2. Que el usuario logueado sea el nominado (nominated_peer=request.user.employee).
    # 3. Que la nominación esté aprobada por el manager (status=APPROVED).
    nomination = get_object_or_404(
        PeerNomination,
        pk=nomination_pk,
        nominated_peer=request.user.employee,
        status=PeerNomination.StatusType.APPROVED
    )

    # --- LÓGICA DE VERIFICACIÓN MEJORADA (Sprint 10) ---
    # Intentamos acceder al objeto PeerEvaluation relacionado (OneToOneField).
    try:
        existing_evaluation = nomination.peer_evaluation
        # Si esta línea se ejecuta, significa que la evaluación ya existe.
        messages.warning(request, "Ya has completado esta evaluación de par.")
        return redirect('home')
    except PeerEvaluation.DoesNotExist:
        # Si se levanta la excepción, significa que la evaluación NO existe.
        pass

    if request.method == 'POST':
        form = PeerEvaluationForm(request.POST)
        if form.is_valid():
            peer_eval = form.save(commit=False)
            peer_eval.nomination = nomination
            peer_eval.save()
            messages.success(request, "Gracias por tu feedback. Tu evaluación ha sido enviada.")
            return redirect('home')
    else:
        form = PeerEvaluationForm()

    # El nombre de la persona a la que se evalúa:
    employee_to_evaluate = nomination.evaluation.employee.user.get_full_name()

    context = {
        'form': form,
        'nomination': nomination,
        'employee_to_evaluate': employee_to_evaluate,
    }
    return render(request, 'performance/peer_evaluation_form.html', context)


@login_required
def manager_performance_dashboard(request):
    manager = request.user.employee

    # Solo los managers pueden acceder a esta vista
    if not manager.reports.exists():
        # Si no es manager, lo redirigimos a su propio dashboard
        return redirect('performance_dashboard')

    active_cycle = PerformanceCycle.objects.filter(status=PerformanceCycle.StatusType.ACTIVE).first()

    team_evaluations = []
    if active_cycle:
        # Obtenemos las evaluaciones de todos los empleados que reportan a este manager
        team_evaluations = Evaluation.objects.filter(
            employee__manager=manager,
            cycle=active_cycle
        ).select_related('employee__user')

    context = {
        'manager': manager,
        'active_cycle': active_cycle,
        'team_evaluations': team_evaluations
    }
    return render(request, 'performance/manager_dashboard.html', context)

