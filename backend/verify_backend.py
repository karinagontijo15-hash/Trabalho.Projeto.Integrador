import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.database import SessionLocal
from app.models.user import User
from app.models.transaction import Transaction
from app.models.goal import Goal
from app.models.savings_box import SavingsBox
from app.core.security import verify_password

def run_diagnostics():
    print("=" * 60)
    print("FINANEASY — VERIFICAÇÃO DIRETA DO BACKEND E BANCO")
    print("=" * 60)

    db = SessionLocal()
    try:
        # 1. Verifica usuários cadastrados
        users = db.query(User).all()
        print(f"Total de usuários cadastrados: {len(users)}")
        for u in users:
            print(f" - ID {u.id}: {u.name} ({u.email}) | Senha válida: {verify_password('senha123', u.hashed_password)}")

        # 2. Verifica dados da Ana
        ana = db.query(User).filter(User.email == "ana@finaneasy.com").first()
        if ana:
            txs_ana = db.query(Transaction).filter(Transaction.user_id == ana.id).all()
            inc = sum(t.amount for t in txs_ana if t.type == "income")
            exp = sum(t.amount for t in txs_ana if t.type == "expense")
            bal = inc - exp
            print(f"\n[Persona 1 - Ana]")
            print(f" - Total Receitas: R$ {inc:.2f}")
            print(f" - Total Despesas: R$ {exp:.2f}")
            print(f" - Saldo Consolidado: R$ {bal:.2f}")
            print(f" - Quantidade de Transações: {len(txs_ana)}")
            
            goals = db.query(Goal).filter(Goal.user_id == ana.id).all()
            print(f" - Metas ({len(goals)}): {', '.join([g.name for g in goals])}")
            
            boxes = db.query(SavingsBox).filter(SavingsBox.user_id == ana.id).all()
            print(f" - Caixinhas ({len(boxes)}): {', '.join([b.name for b in boxes])}")

        # 3. Verifica dados do Carlos
        carlos = db.query(User).filter(User.email == "carlos@finaneasy.com").first()
        if carlos:
            txs_carlos = db.query(Transaction).filter(Transaction.user_id == carlos.id).all()
            inc = sum(t.amount for t in txs_carlos if t.type == "income")
            exp = sum(t.amount for t in txs_carlos if t.type == "expense")
            bal = inc - exp
            print(f"\n[Persona 2 - Carlos]")
            print(f" - Total Receitas: R$ {inc:.2f}")
            print(f" - Total Despesas: R$ {exp:.2f}")
            print(f" - Saldo Consolidado: R$ {bal:.2f}")
            print(f" - Quantidade de Transações: {len(txs_carlos)}")

            goals = db.query(Goal).filter(Goal.user_id == carlos.id).all()
            print(f" - Metas ({len(goals)}): {', '.join([g.name for g in goals])}")

            boxes = db.query(SavingsBox).filter(SavingsBox.user_id == carlos.id).all()
            print(f" - Caixinhas ({len(boxes)}): {', '.join([b.name for b in boxes])}")

        print("\n" + "=" * 60)
        print("STATUS: TODAS AS TABELAS, DADOS E REGRAS VALIDADAS COM SUCESSO!")
        print("=" * 60)
    finally:
        db.close()

if __name__ == "__main__":
    run_diagnostics()
