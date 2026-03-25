from django.db import models


class Link(models.Model):
    CHROME = "chrome"
    EDGE = "edge"
    DEFAULT = "default"

    NAVEGADOR_CHOICES = [
        (CHROME, "Chrome"),
        (EDGE, "Edge"),
        (DEFAULT, "Predeterminado"),
    ]

    nombre = models.CharField(max_length=150)
    url = models.URLField(max_length=500)
    logo = models.ImageField(upload_to="logos/", blank=True, null=True)
    navegador_requerido = models.CharField(max_length=20, choices=NAVEGADOR_CHOICES, default=DEFAULT)
    categoria = models.CharField(max_length=100, blank=True)
    descripcion = models.TextField(blank=True)
    orden = models.PositiveIntegerField(default=0)
    activo = models.BooleanField(default=True)
    creado_en = models.DateTimeField(auto_now_add=True)
    actualizado_en = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["orden", "nombre"]

    def __str__(self):
        return self.nombre