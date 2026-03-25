from django.contrib import messages
from django.db.models import Q
from django.http import JsonResponse
from django.shortcuts import get_object_or_404, redirect, render

from .forms import LinkForm
from .models import Link


def dashboard_home(request):
    return redirect("links:link_list")


def link_list(request):
    q = request.GET.get("q", "").strip()
    navegador = request.GET.get("navegador", "").strip()
    estado = request.GET.get("estado", "").strip()

    links = Link.objects.all()

    if q:
        links = links.filter(
            Q(nombre__icontains=q) |
            Q(url__icontains=q) |
            Q(categoria__icontains=q)
        )

    if navegador:
        links = links.filter(navegador_requerido=navegador)

    if estado == "activos":
        links = links.filter(activo=True)
    elif estado == "inactivos":
        links = links.filter(activo=False)

    context = {
        "links": links,
        "q": q,
        "navegador": navegador,
        "estado": estado,
        "total_links": links.count(),
    }
    return render(request, "links/link_list.html", context)


def link_create(request):
    if request.method == "POST":
        form = LinkForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            messages.success(request, "Acceso creado correctamente.")
            return redirect("links:link_list")
    else:
        form = LinkForm()

    return render(
        request,
        "links/link_form.html",
        {
            "form": form,
            "page_title": "Nuevo acceso",
            "button_text": "Guardar acceso",
        },
    )


def link_update(request, pk):
    link = get_object_or_404(Link, pk=pk)

    if request.method == "POST":
        form = LinkForm(request.POST, request.FILES, instance=link)
        if form.is_valid():
            form.save()
            messages.success(request, "Acceso actualizado correctamente.")
            return redirect("links:link_list")
    else:
        form = LinkForm(instance=link)

    return render(
        request,
        "links/link_form.html",
        {
            "form": form,
            "page_title": "Editar acceso",
            "button_text": "Guardar cambios",
            "link": link,
        },
    )


def link_delete(request, pk):
    link = get_object_or_404(Link, pk=pk)

    if request.method == "POST":
        link.delete()
        messages.success(request, "Acceso eliminado correctamente.")
        return redirect("links:link_list")

    return render(request, "links/link_confirm_delete.html", {"link": link})


def link_toggle_status(request, pk):
    link = get_object_or_404(Link, pk=pk)

    if request.method == "POST":
        link.activo = not link.activo
        link.save(update_fields=["activo", "actualizado_en"])
        messages.success(request, "Estado actualizado correctamente.")

    return redirect("links:link_list")


def api_links(request):
    solo_activos = request.GET.get("solo_activos", "1").strip()
    categoria = request.GET.get("categoria", "").strip()
    navegador = request.GET.get("navegador", "").strip()
    q = request.GET.get("q", "").strip()

    links = Link.objects.all()

    if solo_activos == "1":
        links = links.filter(activo=True)

    if categoria:
        links = links.filter(categoria__icontains=categoria)

    if navegador:
        links = links.filter(navegador_requerido=navegador)

    if q:
        links = links.filter(
            Q(nombre__icontains=q) |
            Q(categoria__icontains=q) |
            Q(url__icontains=q)
        )

    data = []

    for link in links:
        logo_url = ""
        if link.logo:
            logo_url = request.build_absolute_uri(link.logo.url)

        data.append(
            {
                "id": link.id,
                "nombre": link.nombre,
                "url": link.url,
                "logo_url": logo_url,
                "navegador_requerido": link.navegador_requerido,
                "navegador_label": link.get_navegador_requerido_display(),
                "categoria": link.categoria,
                "descripcion": link.descripcion,
                "orden": link.orden,
                "activo": link.activo,
            }
        )

    return JsonResponse(
        {
            "total": len(data),
            "items": data,
        }
    )