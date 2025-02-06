import bcrypt

def hash_password(password: str) -> str:
    salt = bcrypt.gensalt()
    hashed = bcrypt.hashpw(password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def verify_password(provided_password: str, stored_hash: str) -> bool:
    return bcrypt.checkpw(provided_password.encode('utf-8'), stored_hash.encode('utf-8'))

if __name__ == "__main__":
    # Hashear la contraseña
    password = "123456789"
    hashed_password = hash_password(password)
    print(f"Contraseña hasheada: {hashed_password}")
    
    # Verificar la contraseña
    is_valid = verify_password(password, hashed_password)
    print(f"¿La contraseña es válida?: {is_valid}")
