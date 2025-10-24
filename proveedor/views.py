from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from .models import Proveedor

def registrar_proveedor(request):
    if request.method == 'GET':
        return render(request, 'proveedor/registrar_proveedor.html', {
            'username': request.user.username, 
            'user_type': request.user.user_type
        })

    elif request.method == 'POST':
        cedula = request.POST['cedula']
        nombre = request.POST['nombre']
        email = request.POST['email']

        # Validar que la cédula no exista
        if Proveedor.objects.filter(cedula=cedula).exists():
            messages.error(request, 'Cédula ya existe.')
            return redirect('registrar_proveedor')

        # Validar longitud mínima de la cédula
        if len(cedula) < 6:
            messages.error(request, 'La cédula debe tener al menos 6 dígitos.')
            return redirect('registrar_proveedor')

        nuevo_proveedor = Proveedor(
            cedula=cedula,
            nombre=nombre,
            email=email
        )
        nuevo_proveedor.save()

        messages.success(request, 'Proveedor registrado correctamente.')
        return redirect('registrar_proveedor')

def listar_proveedores(request):
    proveedores = Proveedor.objects.filter(activo=True).order_by('nombre')
    return render(request, 'proveedor/listar_proveedores.html', {
        'username': request.user.username,
        'user_type': request.user.user_type,
        'proveedores': proveedores
    })

def editar_proveedor(request, proveedor_id):
    proveedor = get_object_or_404(Proveedor, id=proveedor_id)
    
    if request.method == 'GET':
        return render(request, 'proveedor/editar_proveedor.html', {
            'username': request.user.username,
            'user_type': request.user.user_type,
            'proveedor': proveedor
        })
    
    elif request.method == 'POST':
        cedula = request.POST['cedula']
        nombre = request.POST['nombre']
        email = request.POST['email']

        # Validar que la cédula no exista en otro proveedor
        if Proveedor.objects.filter(cedula=cedula).exclude(id=proveedor_id).exists():
            messages.error(request, 'Cédula ya existe en otro proveedor.')
            return redirect('editar_proveedor', proveedor_id=proveedor_id)

        # Validar longitud mínima de la cédula
        if len(cedula) < 6:
            messages.error(request, 'La cédula debe tener al menos 6 dígitos.')
            return redirect('editar_proveedor', proveedor_id=proveedor_id)

        proveedor.cedula = cedula
        proveedor.nombre = nombre
        proveedor.email = email
        proveedor.save()

        messages.success(request, 'Proveedor actualizado correctamente.')
        return redirect('listar_proveedores')

def eliminar_proveedor(request, proveedor_id):
    proveedor = get_object_or_404(Proveedor, id=proveedor_id)
    
    if request.method == 'POST':
        proveedor.activo = False
        proveedor.save()
        messages.success(request, 'Proveedor eliminado correctamente.')
        return redirect('listar_proveedores')
    
    return render(request, 'proveedor/confirmar_eliminar_proveedor.html', {
        'username': request.user.username,
        'user_type': request.user.user_type,
        'proveedor': proveedor
    })