from datetime import date, timedelta
from sqlalchemy.orm import Session
from app.core.database import SessionLocal
from app.core.security import get_password_hash
from app.models.user import User
from app.models.category import Category
from app.models.transaction import Transaction
from app.models.goal import Goal
from app.models.savings_box import SavingsBox

def seed_database(db: Session = None):
    """
    Popula o banco com dados fictícios baseados nas personas do Documento de Visão:
    - Persona 1: Ana (22 anos, estudante e estagiária)
    - Persona 2: Carlos (38 anos, trabalhador autônomo)
    """
    close_session_at_end = False
    if db is None:
        db = SessionLocal()
        close_session_at_end = True

    try:
        # =========================================================================
        # Persona 1: Ana (Estudante e Estagiária)
        # =========================================================================
        ana = db.query(User).filter(User.email == "ana@finaneasy.com").first()
        if not ana:
            ana = User(
                name="Ana Souza",
                email="ana@finaneasy.com",
                hashed_password=get_password_hash("senha123")
            )
            db.add(ana)
            db.commit()
            db.refresh(ana)

            # Categorias da Ana
            cat_estagio = Category(user_id=ana.id, name="Bolsa Estágio", type="income", color="#198754")
            cat_renda_extra = Category(user_id=ana.id, name="Monitoria Acadêmica", type="income", color="#20c997")
            cat_alimentacao = Category(user_id=ana.id, name="Alimentação e Cantina", type="expense", color="#dc3545")
            cat_transporte = Category(user_id=ana.id, name="Transporte / Ônibus", type="expense", color="#ffc107")
            cat_faculdade = Category(user_id=ana.id, name="Faculdade e Livros", type="expense", color="#0d6efd")
            cat_lazer = Category(user_id=ana.id, name="Lazer e Streaming", type="expense", color="#6f42c1")

            db.add_all([cat_estagio, cat_renda_extra, cat_alimentacao, cat_transporte, cat_faculdade, cat_lazer])
            db.commit()

            today = date.today()
            # Movimentações da Ana (Mês corrente)
            txs_ana = [
                Transaction(user_id=ana.id, category_id=cat_estagio.id, type="income", amount=1600.00, transaction_date=today.replace(day=5), description="Bolsa de Estágio"),
                Transaction(user_id=ana.id, category_id=cat_renda_extra.id, type="income", amount=350.00, transaction_date=today.replace(day=12), description="Monitoria de Algoritmos"),
                Transaction(user_id=ana.id, category_id=cat_transporte.id, type="expense", amount=220.00, transaction_date=today.replace(day=6), description="Recarga Passe Fácil"),
                Transaction(user_id=ana.id, category_id=cat_alimentacao.id, type="expense", amount=340.50, transaction_date=today.replace(day=10), description="Alimentação e Almoço no estágio"),
                Transaction(user_id=ana.id, category_id=cat_faculdade.id, type="expense", amount=180.00, transaction_date=today.replace(day=15), description="Material didático e cópias"),
                Transaction(user_id=ana.id, category_id=cat_lazer.id, type="expense", amount=89.90, transaction_date=today.replace(day=18), description="Cinema e Streaming")
            ]
            db.add_all(txs_ana)

            # Metas da Ana
            goals_ana = [
                Goal(user_id=ana.id, name="Notebook Novo para Estudos", target_amount=3500.00, current_amount=1750.00, deadline=today + timedelta(days=90)),
                Goal(user_id=ana.id, name="Viagem de Formatura", target_amount=2000.00, current_amount=600.00, deadline=today + timedelta(days=180))
            ]
            db.add_all(goals_ana)

            # Caixinhas da Ana
            boxes_ana = [
                SavingsBox(user_id=ana.id, name="Reserva de Emergência", description="Fundo de segurança pessoal", saved_amount=850.00),
                SavingsBox(user_id=ana.id, name="Cursos e Certificações", description="Investimento na carreira tech", saved_amount=300.00)
            ]
            db.add_all(boxes_ana)
            db.commit()

        # =========================================================================
        # Persona 2: Carlos (Trabalhador Autônomo)
        # =========================================================================
        carlos = db.query(User).filter(User.email == "carlos@finaneasy.com").first()
        if not carlos:
            carlos = User(
                name="Carlos Silva",
                email="carlos@finaneasy.com",
                hashed_password=get_password_hash("senha123")
            )
            db.add(carlos)
            db.commit()
            db.refresh(carlos)

            # Categorias do Carlos
            cat_projetos = Category(user_id=carlos.id, name="Serviços e Clientes", type="income", color="#198754")
            cat_renda_passiva = Category(user_id=carlos.id, name="Investimentos", type="income", color="#20c997")
            cat_moradia = Category(user_id=carlos.id, name="Aluguel e Condomínio", type="expense", color="#fd7e14")
            cat_manutencao = Category(user_id=carlos.id, name="Equipamentos e Softwares", type="expense", color="#6f42c1")
            cat_mercado = Category(user_id=carlos.id, name="Supermercado Mensal", type="expense", color="#dc3545")
            cat_combustivel = Category(user_id=carlos.id, name="Combustível e Manutenção", type="expense", color="#ffc107")

            db.add_all([cat_projetos, cat_renda_passiva, cat_moradia, cat_manutencao, cat_mercado, cat_combustivel])
            db.commit()

            today = date.today()
            # Movimentações do Carlos
            txs_carlos = [
                Transaction(user_id=carlos.id, category_id=cat_projetos.id, type="income", amount=5400.00, transaction_date=today.replace(day=3), description="Projeto Web Freelancer Cliente Alfa"),
                Transaction(user_id=carlos.id, category_id=cat_projetos.id, type="income", amount=2800.00, transaction_date=today.replace(day=14), description="Consultoria e Suporte Técnico"),
                Transaction(user_id=carlos.id, category_id=cat_moradia.id, type="expense", amount=1650.00, transaction_date=today.replace(day=5), description="Aluguel do Escritório e Moradia"),
                Transaction(user_id=carlos.id, category_id=cat_mercado.id, type="expense", amount=980.00, transaction_date=today.replace(day=8), description="Compras para o mês"),
                Transaction(user_id=carlos.id, category_id=cat_combustivel.id, type="expense", amount=450.00, transaction_date=today.replace(day=12), description="Abastecimento do veículo"),
                Transaction(user_id=carlos.id, category_id=cat_manutencao.id, type="expense", amount=320.00, transaction_date=today.replace(day=16), description="Licenças de software e hospedagem")
            ]
            db.add_all(txs_carlos)

            # Metas do Carlos
            goals_carlos = [
                Goal(user_id=carlos.id, name="Renovação da Bancada de Trabalho", target_amount=6000.00, current_amount=4200.00, deadline=today + timedelta(days=60)),
                Goal(user_id=carlos.id, name="Reserva de Capital de Giro", target_amount=15000.00, current_amount=9500.00, deadline=today + timedelta(days=240))
            ]
            db.add_all(goals_carlos)

            # Caixinhas do Carlos
            boxes_carlos = [
                SavingsBox(user_id=carlos.id, name="Fundo Tributário (DAS/IRPF)", description="Impostos anuais reservados", saved_amount=3200.00),
                SavingsBox(user_id=carlos.id, name="Férias e Descanso", description="Para tirar 15 dias de folga no final do ano", saved_amount=2150.00)
            ]
            db.add_all(boxes_carlos)
            db.commit()

        print("[FinanEasy Seed] Banco de dados populado com sucesso com as personas Ana e Carlos!")
    finally:
        if close_session_at_end:
            db.close()

if __name__ == "__main__":
    seed_database()
