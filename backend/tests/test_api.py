import pytest
from datetime import date
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base
from app.models.user import User
from app.models.category import Category
from app.models.transaction import Transaction
from app.models.goal import Goal
from app.models.savings_box import SavingsBox
from app.core.security import get_password_hash, verify_password, create_access_token
from app.schemas.transaction import TransactionCreate

# Banco de dados SQLite isolado em arquivo temporário para os testes
TEST_DB_URL = "sqlite:///./test_runner.db"
engine = create_engine(TEST_DB_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="module", autouse=True)
def setup_database():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def db():
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()

def test_user_creation_and_auth(db):
    """Testa criação de usuário, hashing seguro de senha e geração de token JWT."""
    raw_pass = "senhaSegura123"
    hashed = get_password_hash(raw_pass)
    assert verify_password(raw_pass, hashed) is True
    assert verify_password("senhaErrada", hashed) is False

    user = User(
        name="Maria Júlia Tomáz",
        email="mariajulia@teste.com",
        hashed_password=hashed
    )
    db.add(user)
    db.commit()
    db.refresh(user)

    assert user.id is not None
    assert user.email == "mariajulia@teste.com"

    token = create_access_token(user.id)
    assert token is not None
    assert isinstance(token, str)

def test_rules_rn01_to_rn05_transactions(db):
    """
    Testa rigorosamente as regras de negócio:
    - RN01: Campos obrigatórios (valor > 0, data, categoria)
    - RN02: Saldo = Receitas - Despesas
    - RN03: Despesa contabilizada no total de gastos
    - RN04: Receita contabilizada no total de receitas
    - RN05: Movimentação excluída deixa de afetar o saldo
    """
    user = db.query(User).filter(User.email == "mariajulia@teste.com").first()
    assert user is not None

    cat_salario = Category(user_id=user.id, name="Salário", type="income", color="#198754")
    cat_mercado = Category(user_id=user.id, name="Supermercado", type="expense", color="#dc3545")
    db.add_all([cat_salario, cat_mercado])
    db.commit()

    # RN01: Validação de valor positivo com Pydantic schema
    with pytest.raises(Exception):
        TransactionCreate(
            type="income",
            amount=-50.0,  # Valor inválido (deve ser > 0)
            transaction_date=date.today(),
            description="Tentativa Inválida",
            category_id=cat_salario.id
        )

    # RN04: Cadastro de Receita de R$ 5.000,00
    tx_income = Transaction(
        user_id=user.id,
        category_id=cat_salario.id,
        type="income",
        amount=5000.0,
        transaction_date=date.today(),
        description="Salário Mensal"
    )
    db.add(tx_income)
    db.commit()

    # RN03: Cadastro de Despesa de R$ 1.200,00
    tx_expense = Transaction(
        user_id=user.id,
        category_id=cat_mercado.id,
        type="expense",
        amount=1200.0,
        transaction_date=date.today(),
        description="Compras de Mercado"
    )
    db.add(tx_expense)
    db.commit()

    # RN02: Saldo = Receitas - Despesas (5000 - 1200 = 3800)
    txs = db.query(Transaction).filter(Transaction.user_id == user.id).all()
    total_income = sum(t.amount for t in txs if t.type == "income")
    total_expense = sum(t.amount for t in txs if t.type == "expense")
    balance = total_income - total_expense

    assert total_income == 5000.0
    assert total_expense == 1200.0
    assert balance == 3800.0

    # RN05: Exclusão da despesa recalcula o saldo
    db.delete(tx_expense)
    db.commit()

    txs_after = db.query(Transaction).filter(Transaction.user_id == user.id).all()
    total_expense_after = sum(t.amount for t in txs_after if t.type == "expense")
    balance_after = sum(t.amount for t in txs_after if t.type == "income") - total_expense_after

    assert total_expense_after == 0.0
    assert balance_after == 5000.0

def test_goals_progression(db):
    """Testa metas financeiras e cálculo percentual de progresso."""
    user = db.query(User).filter(User.email == "mariajulia@teste.com").first()
    goal = Goal(
        user_id=user.id,
        name="Notebook de Estudos",
        target_amount=4000.0,
        current_amount=1000.0,
        deadline=date.today()
    )
    db.add(goal)
    db.commit()
    db.refresh(goal)

    progress_pct = (goal.current_amount / goal.target_amount) * 100
    assert progress_pct == 25.0

    # Incremento de aporte na meta
    goal.current_amount += 1000.0
    db.commit()
    db.refresh(goal)
    assert (goal.current_amount / goal.target_amount) * 100 == 50.0

def test_savings_box_operations(db):
    """Testa operações de caixinha (aporte e resgate)."""
    user = db.query(User).filter(User.email == "mariajulia@teste.com").first()
    box = SavingsBox(
        user_id=user.id,
        name="Reserva de Emergência",
        saved_amount=500.0
    )
    db.add(box)
    db.commit()
    db.refresh(box)

    # Aporte
    box.saved_amount += 250.0
    db.commit()
    assert box.saved_amount == 750.0

    # Resgate
    box.saved_amount -= 200.0
    db.commit()
    assert box.saved_amount == 550.0
