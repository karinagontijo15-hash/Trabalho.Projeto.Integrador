/**
 * FinanEasy - Lógica de Aplicação Front-end
 * Comunicação com API FastAPI via Cookies HttpOnly (credentials: 'include')
 * Conformidade com WCAG 2.1 (Alertas acessíveis e navegação limpa)
 */

const API_BASE = "/api";

// Utilitário para formatar moeda brasileira BRL
function formatBRL(value) {
  return new Intl.NumberFormat("pt-BR", {
    style: "currency",
    currency: "BRL"
  }).format(value || 0);
}

// Utilitário para formatar data BR (DD/MM/AAAA)
function formatDateBR(dateString) {
  if (!dateString) return "";
  const parts = dateString.split("-");
  if (parts.length === 3) {
    return `${parts[2]}/${parts[1]}/${parts[0]}`;
  }
  return dateString;
}

// Exibição de Notificações Acessíveis (role="alert" / aria-live)
function showToast(message, type = "success") {
  const container = document.getElementById("toast-container");
  if (!container) return;

  const toastId = "toast-" + Date.now();
  const bgClass = type === "success" ? "bg-success text-white" : "bg-danger text-white";
  const icon = type === "success" ? "✓" : "⚠";

  const toastHtml = `
    <div id="${toastId}" class="toast align-items-center ${bgClass} border-0 show mb-2" role="alert" aria-live="assertive" aria-atomic="true">
      <div class="d-flex">
        <div class="toast-body">
          <strong>${icon}</strong> ${message}
        </div>
        <button type="button" class="btn-close btn-close-white me-2 m-auto" data-bs-dismiss="toast" aria-label="Fechar notificação" onclick="document.getElementById('${toastId}').remove()"></button>
      </div>
    </div>
  `;
  container.insertAdjacentHTML("beforeend", toastHtml);

  setTimeout(() => {
    const el = document.getElementById(toastId);
    if (el) el.remove();
  }, 4500);
}

// Cliente HTTP com credenciais HttpOnly incluídas
async function apiRequest(endpoint, options = {}) {
  const defaultHeaders = {
    "Content-Type": "application/json"
  };

  const config = {
    ...options,
    credentials: "include", // Opção B: Envia e recebe os cookies HttpOnly
    headers: {
      ...defaultHeaders,
      ...(options.headers || {})
    }
  };

  try {
    const response = await fetch(`${API_BASE}${endpoint}`, config);

    if (response.status === 401) {
      // Se não autenticado e não estiver na landing ou login, redireciona
      if (!window.location.pathname.endsWith("login.html") && !window.location.pathname.endsWith("index.html") && window.location.pathname !== "/") {
        window.location.href = "/login";
      }
      return null;
    }

    if (response.status === 204) {
      return { success: true };
    }

    const data = await response.json();
    if (!response.ok) {
      throw new Error(data.detail || "Ocorreu um erro ao processar a requisição.");
    }
    return data;
  } catch (error) {
    showToast(error.message, "error");
    throw error;
  }
}

// ==========================================
// Módulos da Tela de Login e Cadastro
// ==========================================
function initAuthPage() {
  const formLogin = document.getElementById("form-login");
  const formRegister = document.getElementById("form-register");
  const tabLogin = document.getElementById("tab-login");
  const tabRegister = document.getElementById("tab-register");

  if (tabLogin && tabRegister) {
    tabLogin.addEventListener("click", () => {
      formLogin.classList.remove("d-none");
      formRegister.classList.add("d-none");
      tabLogin.classList.add("active");
      tabRegister.classList.remove("active");
      tabLogin.setAttribute("aria-selected", "true");
      tabRegister.setAttribute("aria-selected", "false");
    });

    tabRegister.addEventListener("click", () => {
      formRegister.classList.remove("d-none");
      formLogin.classList.add("d-none");
      tabRegister.classList.add("active");
      tabLogin.classList.remove("active");
      tabRegister.setAttribute("aria-selected", "true");
      tabLogin.setAttribute("aria-selected", "false");
    });
  }

  if (formLogin) {
    window.fillPersona = (email, password) => {
      document.getElementById("login-email").value = email;
      document.getElementById("login-password").value = password;
      formLogin.dispatchEvent(new Event("submit", { cancelable: true }));
    };

    formLogin.addEventListener("submit", async (e) => {
      e.preventDefault();
      const email = document.getElementById("login-email").value;
      const password = document.getElementById("login-password").value;

      try {
        const res = await apiRequest("/auth/login", {
          method: "POST",
          body: JSON.stringify({ email, password })
        });
        if (res) {
          showToast("Login realizado com sucesso! Redirecionando...", "success");
          setTimeout(() => {
            window.location.href = "/dashboard";
          }, 800);
        }
      } catch (err) {
        // Erro tratado no apiRequest
      }
    });
  }

  if (formRegister) {
    formRegister.addEventListener("submit", async (e) => {
      e.preventDefault();
      const name = document.getElementById("reg-name").value;
      const email = document.getElementById("reg-email").value;
      const password = document.getElementById("reg-password").value;

      try {
        const res = await apiRequest("/auth/register", {
          method: "POST",
          body: JSON.stringify({ name, email, password })
        });
        if (res) {
          showToast("Cadastro realizado com sucesso! Bem-vindo(a) ao FinanEasy.", "success");
          setTimeout(() => {
            window.location.href = "/dashboard";
          }, 900);
        }
      } catch (err) {
        // Erro tratado no apiRequest
      }
    });
  }
}

// ==========================================
// Módulos do Dashboard Principal
// ==========================================
let currentPeriod = "all";
let userCategories = [];

async function checkAuthAndLoadUser() {
  try {
    const user = await apiRequest("/auth/me");
    if (user) {
      const userNameEl = document.getElementById("user-display-name");
      if (userNameEl) userNameEl.textContent = user.name;
    }
  } catch (err) {
    window.location.href = "/login";
  }
}

async function loadCategories() {
  try {
    const cats = await apiRequest("/categories");
    if (cats) {
      userCategories = cats;
      const select = document.getElementById("tx-category");
      if (select) {
        select.innerHTML = '<option value="">Selecione uma categoria...</option>';
        cats.forEach(c => {
          const opt = document.createElement("option");
          opt.value = c.id;
          opt.textContent = `${c.name} (${c.type === "income" ? "Receita" : "Despesa"})`;
          select.appendChild(opt);
        });
      }
    }
  } catch (err) {
    console.error("Erro ao carregar categorias", err);
  }
}

async function loadSummary() {
  try {
    const summary = await apiRequest(`/transactions/summary?period=${currentPeriod}`);
    if (summary) {
      document.getElementById("summary-income").textContent = formatBRL(summary.total_income);
      document.getElementById("summary-expense").textContent = formatBRL(summary.total_expense);
      
      const balanceEl = document.getElementById("summary-balance");
      balanceEl.textContent = formatBRL(summary.balance);
      
      if (summary.balance < 0) {
        balanceEl.classList.remove("text-success", "text-dark");
        balanceEl.classList.add("text-danger");
      } else {
        balanceEl.classList.remove("text-danger");
        balanceEl.classList.add("text-success");
      }
    }
  } catch (err) {
    console.error("Erro ao carregar resumo financeiro", err);
  }
}

async function loadTransactions() {
  try {
    const transactions = await apiRequest(`/transactions?period=${currentPeriod}`);
    const tbody = document.getElementById("transactions-tbody");
    if (!tbody) return;

    if (!transactions || transactions.length === 0) {
      tbody.innerHTML = `
        <tr>
          <td colspan="5" class="text-center text-muted py-4">
            Nenhuma movimentação registrada para este período. Clique em <strong>"Nova Transação"</strong> para começar!
          </td>
        </tr>
      `;
      return;
    }

    tbody.innerHTML = transactions.map(tx => {
      const isIncome = tx.type === "income";
      const badgeClass = isIncome ? "badge-income" : "badge-expense";
      const typeLabel = isIncome ? "Receita" : "Despesa";
      const signal = isIncome ? "+" : "-";
      const catName = tx.category ? tx.category.name : "Geral";

      return `
        <tr>
          <td><strong>${formatDateBR(tx.transaction_date)}</strong></td>
          <td>${tx.description}</td>
          <td><span class="badge ${badgeClass} px-2 py-1">${catName}</span></td>
          <td class="fw-bold ${isIncome ? 'text-success' : 'text-danger'}">
            ${signal} ${formatBRL(tx.amount)}
          </td>
          <td class="text-end">
            <button class="btn btn-sm btn-outline-danger" onclick="deleteTransaction(${tx.id})" title="Excluir movimentação" aria-label="Excluir movimentação ${tx.description}">
              Excluir
            </button>
          </td>
        </tr>
      `;
    }).join("");
  } catch (err) {
    console.error("Erro ao carregar movimentações", err);
  }
}

async function deleteTransaction(id) {
  if (!confirm("Tem certeza que deseja excluir esta movimentação?")) return;
  try {
    await apiRequest(`/transactions/${id}`, { method: "DELETE" });
    showToast("Movimentação excluída com sucesso! Saldo recalculado (RN05).", "success");
    loadSummary();
    loadTransactions();
  } catch (err) {
    // Erro exibido no apiRequest
  }
}

async function loadGoals() {
  try {
    const goals = await apiRequest("/goals");
    const container = document.getElementById("goals-container");
    if (!container) return;

    if (!goals || goals.length === 0) {
      container.innerHTML = `
        <div class="col-12 text-center text-muted py-3">
          Nenhuma meta cadastrada. Defina objetivos para acompanhar seu progresso!
        </div>
      `;
      return;
    }

    container.innerHTML = goals.map(g => {
      const remaining = Math.max(0, g.target_amount - g.current_amount);
      return `
        <div class="col-md-6 col-lg-4 mb-3">
          <div class="card card-goal p-3 h-100">
            <div class="d-flex justify-content-between align-items-center mb-2">
              <h3 class="h6 fw-bold mb-0">${g.name}</h3>
              <span class="badge bg-warning text-dark fw-bold">${g.progress_percentage}%</span>
            </div>
            <div class="progress mb-2" style="height: 10px;" role="progressbar" aria-valuenow="${g.progress_percentage}" aria-valuemin="0" aria-valuemax="100">
              <div class="progress-bar progress-bar-fe" style="width: ${g.progress_percentage}%;"></div>
            </div>
            <p class="small text-muted mb-1">
              Guardado: <strong>${formatBRL(g.current_amount)}</strong> de ${formatBRL(g.target_amount)}
            </p>
            <p class="small text-muted mb-3">
              Faltam: <strong>${formatBRL(remaining)}</strong> ${g.deadline ? `| Prazo: ${formatDateBR(g.deadline)}` : ''}
            </p>
            <div class="mt-auto d-flex gap-2">
              <button class="btn btn-sm btn-fe-outline w-100" onclick="promptAddGoalAmount(${g.id}, ${g.current_amount})" aria-label="Adicionar valor à meta ${g.name}">
                + Progresso
              </button>
              <button class="btn btn-sm btn-outline-danger" onclick="deleteGoal(${g.id})" title="Excluir meta" aria-label="Excluir meta ${g.name}">
                ✕
              </button>
            </div>
          </div>
        </div>
      `;
    }).join("");
  } catch (err) {
    console.error("Erro ao carregar metas", err);
  }
}

async function promptAddGoalAmount(goalId, currentAmount) {
  const amountStr = prompt("Informe o valor a adicionar nesta meta (R$):");
  if (!amountStr) return;
  const amount = parseFloat(amountStr.replace(",", "."));
  if (isNaN(amount) || amount <= 0) {
    showToast("Por favor, informe um valor válido maior que zero.", "error");
    return;
  }

  try {
    await apiRequest(`/goals/${goalId}`, {
      method: "PUT",
      body: JSON.stringify({ current_amount: currentAmount + amount })
    });
    showToast("Progresso da meta atualizado!", "success");
    loadGoals();
  } catch (err) {}
}

async function deleteGoal(id) {
  if (!confirm("Deseja realmente remover esta meta?")) return;
  try {
    await apiRequest(`/goals/${id}`, { method: "DELETE" });
    showToast("Meta removida com sucesso.", "success");
    loadGoals();
  } catch (err) {}
}

async function loadSavingsBoxes() {
  try {
    const boxes = await apiRequest("/savings-boxes");
    const container = document.getElementById("boxes-container");
    if (!container) return;

    if (!boxes || boxes.length === 0) {
      container.innerHTML = `
        <div class="col-12 text-center text-muted py-3">
          Nenhuma caixinha criada. Crie caixinhas para guardar reservas de emergência ou viagens!
        </div>
      `;
      return;
    }

    container.innerHTML = boxes.map(b => `
      <div class="col-md-6 col-lg-4 mb-3">
        <div class="card card-box p-3 h-100">
          <div class="d-flex justify-content-between align-items-center mb-1">
            <h3 class="h6 fw-bold mb-0">${b.name}</h3>
            <button class="btn btn-sm btn-link text-danger p-0" onclick="deleteBox(${b.id})" title="Excluir caixinha" aria-label="Excluir caixinha ${b.name}">✕</button>
          </div>
          <p class="small text-muted mb-2">${b.description || 'Reserva financeira'}</p>
          <div class="p-2 mb-3 bg-light rounded text-center">
            <span class="small text-muted d-block">Total Reservado</span>
            <span class="h5 fw-bold text-success mb-0">${formatBRL(b.saved_amount)}</span>
          </div>
          <div class="mt-auto d-flex gap-2">
            <button class="btn btn-sm btn-fe-primary w-50" onclick="promptBoxOperation(${b.id}, 'deposit')" aria-label="Guardar na caixinha ${b.name}">
              Guardar
            </button>
            <button class="btn btn-sm btn-fe-outline w-50" onclick="promptBoxOperation(${b.id}, 'withdraw')" aria-label="Resgatar da caixinha ${b.name}">
              Resgatar
            </button>
          </div>
        </div>
      </div>
    `).join("");
  } catch (err) {
    console.error("Erro ao carregar caixinhas", err);
  }
}

async function promptBoxOperation(boxId, type) {
  const actionName = type === "deposit" ? "guardar" : "resgatar";
  const amountStr = prompt(`Informe o valor para ${actionName} na caixinha (R$):`);
  if (!amountStr) return;
  const amount = parseFloat(amountStr.replace(",", "."));
  if (isNaN(amount) || amount <= 0) {
    showToast("Informe um valor válido maior que zero.", "error");
    return;
  }

  try {
    await apiRequest(`/savings-boxes/${boxId}/${type}`, {
      method: "POST",
      body: JSON.stringify({ amount })
    });
    showToast(`Operação de ${actionName} concluída com sucesso!`, "success");
    loadSavingsBoxes();
  } catch (err) {}
}

async function deleteBox(id) {
  if (!confirm("Deseja realmente remover esta caixinha?")) return;
  try {
    await apiRequest(`/savings-boxes/${id}`, { method: "DELETE" });
    showToast("Caixinha removida.", "success");
    loadSavingsBoxes();
  } catch (err) {}
}

function initDashboardEvents() {
  // Filtro de Período (RF06)
  const periodSelect = document.getElementById("filter-period");
  if (periodSelect) {
    periodSelect.addEventListener("change", (e) => {
      currentPeriod = e.target.value;
      loadSummary();
      loadTransactions();
    });
  }

  // Formulário Nova Transação (RF01, RF02, RN01)
  const formTx = document.getElementById("form-transaction");
  if (formTx) {
    formTx.addEventListener("submit", async (e) => {
      e.preventDefault();
      const type = document.getElementById("tx-type").value;
      const amount = parseFloat(document.getElementById("tx-amount").value);
      const transaction_date = document.getElementById("tx-date").value;
      const category_id = parseInt(document.getElementById("tx-category").value, 10);
      const description = document.getElementById("tx-description").value;

      try {
        await apiRequest("/transactions", {
          method: "POST",
          body: JSON.stringify({
            type,
            amount,
            transaction_date,
            category_id,
            description
          })
        });

        showToast("Movimentação cadastrada com sucesso! (RN02/RN03/RN04)", "success");
        formTx.reset();
        
        // Fecha o modal via Bootstrap API
        const modalEl = document.getElementById("modalTransaction");
        const modal = bootstrap.Modal.getInstance(modalEl);
        if (modal) modal.hide();

        loadSummary();
        loadTransactions();
      } catch (err) {}
    });
  }

  // Formulário Nova Meta
  const formGoal = document.getElementById("form-goal");
  if (formGoal) {
    formGoal.addEventListener("submit", async (e) => {
      e.preventDefault();
      const name = document.getElementById("goal-name").value;
      const target_amount = parseFloat(document.getElementById("goal-target").value);
      const current_amount = parseFloat(document.getElementById("goal-current").value || 0);
      const deadline = document.getElementById("goal-deadline").value || null;

      try {
        await apiRequest("/goals", {
          method: "POST",
          body: JSON.stringify({ name, target_amount, current_amount, deadline })
        });
        showToast("Meta financeira cadastrada com sucesso!", "success");
        formGoal.reset();
        const modal = bootstrap.Modal.getInstance(document.getElementById("modalGoal"));
        if (modal) modal.hide();
        loadGoals();
      } catch (err) {}
    });
  }

  // Formulário Nova Caixinha
  const formBox = document.getElementById("form-box");
  if (formBox) {
    formBox.addEventListener("submit", async (e) => {
      e.preventDefault();
      const name = document.getElementById("box-name").value;
      const description = document.getElementById("box-desc").value;
      const saved_amount = parseFloat(document.getElementById("box-initial").value || 0);

      try {
        await apiRequest("/savings-boxes", {
          method: "POST",
          body: JSON.stringify({ name, description, saved_amount })
        });
        showToast("Caixinha criada com sucesso!", "success");
        formBox.reset();
        const modal = bootstrap.Modal.getInstance(document.getElementById("modalBox"));
        if (modal) modal.hide();
        loadSavingsBoxes();
      } catch (err) {}
    });
  }

  // Botão de Logout
  const btnLogout = document.getElementById("btn-logout");
  if (btnLogout) {
    btnLogout.addEventListener("click", async () => {
      await apiRequest("/auth/logout", { method: "POST" });
      showToast("Você saiu da sua conta.", "success");
      setTimeout(() => {
        window.location.href = "/login";
      }, 500);
    });
  }
}

// Inicializador conforme a página aberta
document.addEventListener("DOMContentLoaded", () => {
  if (document.getElementById("form-login")) {
    initAuthPage();
  }
  if (document.getElementById("dashboard-root")) {
    checkAuthAndLoadUser();
    loadCategories();
    loadSummary();
    loadTransactions();
    loadGoals();
    loadSavingsBoxes();
    initDashboardEvents();
  }
});
