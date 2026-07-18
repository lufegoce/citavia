from rest_framework.routers import DefaultRouter
from django.urls import path
from .views import (EPSViewSet, ClienteViewSet, TramiteViewSet,
                    NotificacionViewSet, DocumentoTramiteViewSet,
                    UsuarioViewSet, ParametroSistemaViewSet, MeView)

router = DefaultRouter()
router.register('eps', EPSViewSet)
router.register('clientes', ClienteViewSet)
router.register('tramites', TramiteViewSet)
router.register('notificaciones', NotificacionViewSet)
router.register('documentos', DocumentoTramiteViewSet)
router.register('usuarios', UsuarioViewSet)
router.register('parametros', ParametroSistemaViewSet)

urlpatterns = router.urls + [path('me/', MeView.as_view())]
