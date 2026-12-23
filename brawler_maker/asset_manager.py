"""Asset management for textures and 3D models."""
import os
import shutil

VALID_3D_EXTENSIONS = {'.scw', '.glb', '.dae', '.obj'}
VALID_TEXTURE_EXTENSIONS = {'.png', '.ktx', '.pvr'}


class AssetManager:
    @staticmethod
    def is_supported_3d_extension(file_path_or_ext: str) -> bool:
        if not file_path_or_ext:
            return False
        _, ext = os.path.splitext(file_path_or_ext)
        if not ext and file_path_or_ext.startswith('.'):
            ext = file_path_or_ext
        return ext.lower() in VALID_3D_EXTENSIONS

    @staticmethod
    def is_supported_texture_extension(file_path_or_ext: str) -> bool:
        if not file_path_or_ext:
            return False
        _, ext = os.path.splitext(file_path_or_ext)
        if not ext and file_path_or_ext.startswith('.'):
            ext = file_path_or_ext
        return ext.lower() in VALID_TEXTURE_EXTENSIONS

    @classmethod
    def is_valid_3d_model(cls, file_path: str) -> bool:
        if not file_path or not os.path.isfile(file_path):
            return False
        return cls.is_supported_3d_extension(file_path)

    @classmethod
    def is_valid_texture(cls, file_path: str) -> bool:
        if not file_path or not os.path.isfile(file_path):
            return False
        return cls.is_supported_texture_extension(file_path)

    @staticmethod
    def copy_3d_model(source_model_path: str, target_sc3d_dir: str) -> str:
        """Copies custom 3D model into the sc3d directory."""
        if not source_model_path:
            raise ValueError("No 3D model path provided.")
        if not os.path.isfile(source_model_path):
            raise FileNotFoundError(f"3D model file not found: {source_model_path}")

        os.makedirs(target_sc3d_dir, exist_ok=True)
        filename = os.path.basename(source_model_path)
        dest_path = os.path.join(target_sc3d_dir, filename)

        # Only copy if source and destination are different
        if os.path.abspath(source_model_path) != os.path.abspath(dest_path):
            shutil.copy2(source_model_path, dest_path)
            print(f"Copied custom 3D model '{filename}' to '{target_sc3d_dir}'")
        return filename

    @staticmethod
    def copy_texture(source_texture_path: str, target_sc3d_dir: str) -> str:
        """Copies custom texture into the sc3d directory."""
        if not source_texture_path:
            raise ValueError("No texture path provided.")
        if not os.path.isfile(source_texture_path):
            raise FileNotFoundError(f"Texture file not found: {source_texture_path}")

        os.makedirs(target_sc3d_dir, exist_ok=True)
        filename = os.path.basename(source_texture_path)
        dest_path = os.path.join(target_sc3d_dir, filename)

        # Only copy if source and destination are different
        if os.path.abspath(source_texture_path) != os.path.abspath(dest_path):
            shutil.copy2(source_texture_path, dest_path)
            print(f"Copied custom texture '{filename}' to '{target_sc3d_dir}'")
        return filename
