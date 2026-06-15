import math

def get_key_order(key):
    """
    Returns a list of column indices sorted based on the characters of the key.
    Uses a stable sort to handle duplicate characters in the key correctly.
    """
    # Create pairs of (original_index, char)
    key_with_indices = list(enumerate(key))
    # Sort alphabetically by character, case-insensitively, keeping original index order for duplicates
    sorted_key = sorted(key_with_indices, key=lambda x: x[1].upper())
    return [item[0] for item in sorted_key]

def encrypt_columnar(text, key, pad_char='X'):
    """
    Encrypts the text using Columnar Transposition Cipher with the given key.
    """
    if not key:
        raise ValueError("Key cannot be empty.")
    
    num_cols = len(key)
    num_rows = math.ceil(len(text) / num_cols)
    
    if not pad_char:
        pad_char = ' '
    elif len(pad_char) > 1:
        pad_char = pad_char[0]
        
    padded_len = num_rows * num_cols
    padded_text = text + pad_char * (padded_len - len(text))
    
    # Create the grid row by row
    grid = [padded_text[i:i+num_cols] for i in range(0, len(padded_text), num_cols)]
    
    # Read columns in key order
    key_order = get_key_order(key)
    ciphertext = ""
    for col in key_order:
        for row in grid:
            ciphertext += row[col]
            
    return ciphertext

def decrypt_columnar(ciphertext, key, pad_char='X'):
    """
    Decrypts the ciphertext using Columnar Transposition Cipher with the given key.
    """
    if not key:
        raise ValueError("Key cannot be empty.")
        
    num_cols = len(key)
    
    # Pad ciphertext if its length is not a multiple of column count (should not happen in normal cases)
    if len(ciphertext) % num_cols != 0:
        ciphertext = ciphertext + ' ' * (num_cols - (len(ciphertext) % num_cols))
        
    num_rows = len(ciphertext) // num_cols
    
    # Create an empty grid of size num_rows x num_cols
    grid = [['' for _ in range(num_cols)] for _ in range(num_rows)]
    
    # Fill the grid column by column in the key_order
    key_order = get_key_order(key)
    idx = 0
    for col in key_order:
        for row in range(num_rows):
            if idx < len(ciphertext):
                grid[row][col] = ciphertext[idx]
                idx += 1
                
    # Reconstruct the plaintext row by row
    plaintext = ""
    for row in grid:
        plaintext += "".join(row)
        
    return plaintext
