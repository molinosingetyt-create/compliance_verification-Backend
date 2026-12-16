import logging

from sqlalchemy.orm import Session

from app.models.permission import Permission
from app.models.role import Role
from app.models.role_permission import RolePermission
from app.models.user import User

logger = logging.getLogger(__name__)


class RbacController:
    """Semillas y utilidades de perfiles (roles) + permisos."""

    @staticmethod
    def seed(db: Session) -> None:
        """
        Crea permisos base y perfiles:
        - administrador: todo (incluye administración de usuarios)
        - ingeniero: ver + crear + editar muestreo
        - auxiliar: ver + crear muestreo (sin editar)
        - consulta: verificación limitada (sin cumplimiento ni T1/T2, solo lectura)

        Los permisos de empaque (packaging:manage-*) se dan por defecto solo al
        administrador; el resto se asigna desde Configuración → Perfiles.
        """
        definitions = [
            ("sampling:view", "Ver muestreos, listados y detalles"),
            ("sampling:view-limited", "Ver verificaciones sin resultado de cumplimiento ni errores T1/T2"),
            ("sampling:view-all", "Ver todos los muestreos (dashboard y verificaciones)"),
            ("sampling:view-own", "Ver solo los muestreos realizados por el usuario"),
            ("sampling:create", "Crear muestreo"),
            ("sampling:edit", "Editar muestreo / contenido neto"),
            ("sampling:edit-package", "Editar pesos de empaque (bolsas vacías)"),
            ("sampling:edit-data", "Editar datos de la muestra (producto, marca, gramaje, máquina, lote, fechas)"),
            ("sampling:review", "Marcar muestreos como revisados"),
            ("sampling:delete", "Eliminar muestreos"),
            ("users:manage", "Administrar usuarios, perfiles y permisos"),
            ("catalog:manage", "Administrar productos, marcas, gramajes, áreas, unidades/hora y tamaños de lote"),
            ("packaging:manage-suppliers", "Administrar proveedores de empaque (crear, editar, eliminar)"),
            ("packaging:manage-bag-designs", "Administrar diseños de bolsa (crear, editar, eliminar)"),
            ("packaging:manage-types", "Administrar tipos de empaque (crear, editar, eliminar)"),
        ]
        created_codes: set[str] = set()
        for code, desc in definitions:
            p = db.query(Permission).filter(Permission.code == code).first()
            if not p:
                db.add(Permission(code=code, description=desc))
                created_codes.add(code)
        db.commit()

        profiles = {
            "administrador": [
                "sampling:view",
                "sampling:view-all",
                "sampling:create",
                "sampling:edit",
                "sampling:edit-package",
                "sampling:edit-data",
                "sampling:review",
                "sampling:delete",
                "users:manage",
                "catalog:manage",
                "packaging:manage-suppliers",
                "packaging:manage-bag-designs",
                "packaging:manage-types",
            ],
            "ingeniero": [
                "sampling:view",
                "sampling:view-all",
                "sampling:create",
                "sampling:edit",
                "sampling:edit-package",
                "sampling:edit-data",
                "sampling:review",
                "sampling:delete",
                "catalog:manage",
            ],
            "auxiliar": ["sampling:view", "sampling:view-own", "sampling:create"],
            "consulta": ["sampling:view-limited", "sampling:view-own"],
        }

        # Las asignaciones por defecto solo se aplican:
        #   - a un perfil recién creado (recibe toda su lista), o
        #   - con permisos recién creados en esta ejecución (se dan a los perfiles que los
        #     tienen en su lista por defecto).
        # Nunca se quitan permisos: lo que se asigne o retire desde la pantalla de
        # Perfiles se conserva entre reinicios.
        for role_name, codes in profiles.items():
            role = db.query(Role).filter(Role.name == role_name).first()
            is_new_role = role is None
            if is_new_role:
                role = Role(name=role_name)
                db.add(role)
                db.commit()
                db.refresh(role)

            default_codes = set(codes) if is_new_role else set(codes) & created_codes
            if not default_codes:
                continue
            perm_ids = {
                p.id
                for p in db.query(Permission).filter(Permission.code.in_(default_codes)).all()
            }
            existing_ids = {
                rp.permission_id
                for rp in db.query(RolePermission).filter(RolePermission.role_id == role.id).all()
            }
            for pid in perm_ids - existing_ids:
                db.add(RolePermission(role_id=role.id, permission_id=pid))

        # Salvaguarda: el perfil administrador siempre conserva users:manage para que
        # nadie quede sin acceso a la administración de perfiles y permisos.
        admin_role = db.query(Role).filter(Role.name == "administrador").first()
        users_perm = db.query(Permission).filter(Permission.code == "users:manage").first()
        if admin_role and users_perm:
            has_it = (
                db.query(RolePermission)
                .filter(
                    RolePermission.role_id == admin_role.id,
                    RolePermission.permission_id == users_perm.id,
                )
                .first()
            )
            if not has_it:
                db.add(RolePermission(role_id=admin_role.id, permission_id=users_perm.id))

        db.commit()
        logger.info("RBAC: permisos y perfiles (administrador/ingeniero/auxiliar/consulta) verificados.")

        # Migración suave desde roles viejos (si existían)
        legacy_map = {"admin": "administrador", "editor": "ingeniero", "viewer": "auxiliar"}
        for old_name, new_name in legacy_map.items():
            old = db.query(Role).filter(Role.name == old_name).first()
            new = db.query(Role).filter(Role.name == new_name).first()
            if old and new:
                db.query(User).filter(User.role_id == old.id).update(
                    {"role_id": new.id}, synchronize_session=False
                )
        db.commit()
