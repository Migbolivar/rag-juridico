"""Cryptographic module for document hashing and security."""

import hashlib
from datetime import datetime
import json
from pathlib import Path
from typing import Dict, Any, Optional


class DocumentHasher:
    """
    Handles cryptographic hashing of documents for integrity verification.
    
    Supports:
    - SHA-256 hashing (primary)
    - MD5 hashing (legacy)
    - Hash format storage for comparison
    - Registry integration for document verification
    """
    
    ALGORITHM = "SHA-256"
    SUPPORTED_ALGORITHMS = {"MD5", "SHA-256", "SHA-1"}
    
    def __init__(self, algorithm: str = "SHA-256"):
        if algorithm not in self.SUPPORTED_ALGORITHMS:
            raise ValueError(f"Unsupported algorithm: {algorithm}. Choose from {self.SUPPORTED_ALGORITHMS}")
        self.algorithm = algorithm
    
    def hash_file(self, filepath: Path) -> Dict[str, Any]:
        """
        Compute hash of a file.
        
        Returns dict with:
        - algorithm: hash algorithm used
        - hash: hexadecimal hash value
        - file_size: size in bytes
        - file_path: original path
        - timestamp: ISO format timestamp
        """
        try:
            hash_func = hashlib.new(self.algorithm)
            file_size = 0
            
            with open(filepath, 'rb') as f:
                while True:
                    chunk = f.read(8192)
                    if not chunk:
                        break
                    hash_func.update(chunk)
                    file_size += len(chunk)
            
            return {
                "algorithm": self.algorithm,
                "hash": hash_func.hexdigest(),
                "file_size": file_size,
                "file_path": str(filepath),
                "timestamp": datetime.utcnow().isoformat() + "-04:00",
            }
        except FileNotFoundError:
            return {"error": f"File not found: {filepath}"}
        except Exception as e:
            return {"error": f"Hashing error: {str(e)}"}
    
    def hash_content(self, content: bytes) -> Dict[str, Any]:
        """
        Compute hash of raw content bytes.
        """
        hash_func = hashlib.new(self.algorithm)
        hash_func.update(content)
        
        return {
            "algorithm": self.algorithm,
            "hash": hash_func.hexdigest(),
            "content_size": len(content),
            "timestamp": datetime.utcnow().isoformat() + "-04:00",
        }
    
    def verify_hash(self, file_hash: Dict[str, Any], expected_hash: str) -> bool:
        """
        Verify if a computed hash matches an expected hash.
        """
        if "hash" not in file_hash:
            return False
        return file_hash["hash"].lower() == expected_hash.lower()
    
    def format_for_salida(self, hash_result: Dict[str, Any]) -> str:
        """
        Format hash result for inclusion in salida.json.
        """
        return json.dumps({
            "algoritmo": hash_result["algorithm"],
            "hash": hash_result["hash"],
            "tamaño_archivo": hash_result["file_size"],
            "huella_ digital": hash_result["hash"][:16] + "..."  # truncated for display
        }, ensure_ascii=False, indent=2)


def main():
    """CLI entry point for document hashing."""
    import sys
    import json
    
    if len(sys.argv) < 2:
        print("Usage: python document_hasher.py <file_path> [--algorithm SHA-256]")
        sys.exit(1)
    
    algo = "SHA-256"
    if len(sys.argv) > 2 and sys.argv[2] == "--algorithm":
        algo = sys.argv[3] if len(sys.argv) > 3 else "SHA-256"
    
    hasher = DocumentHasher(algorithm=algo)
    filepath = Path(sys.argv[1])
    
    if not filepath.exists():
        print(f"❌ File not found: {filepath}")
        sys.exit(1)
    
    result = hasher.hash_file(filepath)
    
    if "error" in result:
        print(f"❌ {result['error']}")
        sys.exit(1)
    
    print(f"✓ Document hashed successfully")
    print(f"  Algorithm: {result['algorithm']}")
    print(f"  Hash: {result['hash']}")
    print(f"  File size: {result['file_size']:,} bytes")
    
    # Format for salida.json
    formatted = hasher.format_for_salida(result)
    print(f"\n--- For salida.json ---")
    print(formatted)


if __name__ == "__main__":
    main()
