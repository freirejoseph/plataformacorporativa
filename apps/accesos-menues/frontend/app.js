const state = {
  baseKpis: [
    { cls: 'KPIUsuariosTotales', tone: 'azul', icon: 'U', title: 'Usuarios Totales', key: 'usuarios_totales', detail: 'Registros de la base actual', trend: 'Datos reales' },
    { cls: 'KPIRolesCreados', tone: 'verde', icon: 'R', title: 'Roles Creados', key: 'roles_creados', detail: 'Perfiles configurados', trend: 'RBAC persistido' },
    { cls: 'KPIModulosDisponibles', tone: 'morado', icon: 'M', title: 'Modulos Disponibles', key: 'modulos', detail: 'Catalogo de la plataforma', trend: 'Configuracion' },
    { cls: 'KPISesionesActivas', tone: 'naranja', icon: 'S', title: 'Sesiones Activas', key: 'sesiones_activas', detail: 'Sesiones vigentes en SQLite', trend: 'Control de acceso' },
    { cls: 'KPIPortalesConectados', tone: 'cyan', icon: 'P', title: 'Portales Registrados', key: 'portales', detail: 'Catalogo de portales activos', trend: 'No implica integracion' },
    { cls: 'KPIFechaHoraSistema', tone: 'azul', icon: 'H', title: 'Fecha y Hora', key: 'clock', detail: '20/05/2024', trend: 'Lunes' }
  ],
  users: [],
  roles: [],
  groups: [],
  menus: [],
  options: [],
  permissions: [],
  activity: [],
  moduleCatalog: [],
  moduleContext: null,
  clock: { time: '', date: '', day: '' },
  quickActions: [
    ['Crear usuario', 'Persona +', 'Alta de usuario'],
    ['Crear rol', 'Shield +', 'Definir perfil'],
    ['Asignar permisos', 'Matrix', 'Configurar accesos'],
    ['Asignar accesos a portal', 'Portal', 'Vincular modulo'],
    ['Importar usuarios', 'Upload', 'Carga masiva'],
    ['Grupos', 'Team', 'Gestion de grupos'],
    ['Politicas de acceso', 'Lock', 'Reglas de seguridad'],
    ['Auditoria', 'Log', 'Trazabilidad'],
    ['Respaldos', 'Backup', 'Copias de seguridad'],
    ['Configuracion', 'Gear', 'Parametros del sistema']
  ]
};

const EXTERNAL_PORTAL_DEFAULTS = [
  {
    sistema: 'SYSPRO',
    nombre: 'SYSPRO ERP',
    url_acceso: 'http://192.168.1.40/',
    ejecutable: 'C:\\SYSPRO61\\BASE\\IMPCSC.EXE',
    wcf: '192.168.1.4:1978',
    basedir: '0',
    compania: '1',
    modo_completo: true
  },
  {
    sistema: 'ODOO8',
    nombre: 'Odoo 8',
    url_acceso: 'http://192.168.1.2:8069',
    ejecutable: '',
    wcf: '',
    basedir: '',
    compania: '',
    modo_completo: false
  },
  {
    sistema: 'ODOO19',
    nombre: 'Odoo 19',
    url_acceso: 'http://192.168.1.6:8069/web/login?db=ODOOPESA&redirect=%2Fodoo%3F',
    ejecutable: '',
    wcf: '',
    basedir: '',
    compania: '',
    modo_completo: false
  }
];

function renderExternalAccessFields(accesses = null) {
  const target = document.getElementById('externalAccessFields');
  if (!target) return;
  const current = new Map((accesses || []).map((item) => [item.sistema, item]));
  target.innerHTML = EXTERNAL_PORTAL_DEFAULTS.map((defaults) => {
    const access = current.get(defaults.sistema) || {
      ...defaults,
      usuario_externo: '',
      perfil: '',
      notas: '',
      ejecutable: defaults.ejecutable || '',
      wcf: defaults.wcf || '',
      basedir: defaults.basedir || '',
      compania: defaults.compania || '',
      modo_completo: Boolean(defaults.modo_completo),
      estado: 'INACTIVO',
      configurado: false,
      clave_configurada: false
    };
    const isSyspro = defaults.sistema === 'SYSPRO';
    return `
      <article class="ExternalAccessCard" data-external-system="${escapeHtml(defaults.sistema)}" data-configured="${access.configurado ? 'true' : 'false'}">
        <div class="ExternalAccessHeader">
          <strong>${escapeHtml(defaults.nombre)}</strong>
          <select data-field="estado" aria-label="Estado de ${escapeHtml(defaults.nombre)}">
            <option value="ACTIVO" ${access.estado === 'ACTIVO' ? 'selected' : ''}>ACTIVO</option>
            <option value="INACTIVO" ${access.estado !== 'ACTIVO' ? 'selected' : ''}>INACTIVO</option>
          </select>
        </div>
        <div class="ExternalAccessGrid">
          <label>
            <span>Usuario externo</span>
            <input data-field="usuario_externo" type="text" maxlength="120" value="${escapeHtml(access.usuario_externo || '')}" placeholder="Usuario de ${escapeHtml(defaults.nombre)}">
          </label>
          <label>
            <span>Contraseña</span>
            <div class="ExternalPasswordField">
              <input data-field="clave_externa" type="password" maxlength="256" autocomplete="new-password" placeholder="${access.clave_configurada ? 'Configurada · vacío conserva la actual' : 'Sin configurar'}">
              <button type="button" data-reveal-external ${access.clave_configurada ? '' : 'disabled'}>Ver</button>
            </div>
          </label>
          <label>
            <span>Perfil / rol</span>
            <input data-field="perfil" type="text" maxlength="120" value="${escapeHtml(access.perfil || '')}" placeholder="Perfil en el portal externo">
          </label>
          <label>
            <span>URL de acceso</span>
            <input data-field="url_acceso" type="text" maxlength="255" value="${escapeHtml(access.url_acceso || defaults.url_acceso)}">
          </label>
          ${
            isSyspro
              ? `
                <label class="ExternalAccessWide">
                  <span>Programa / ejecutable</span>
                  <input data-field="ejecutable" type="text" maxlength="260" value="${escapeHtml(access.ejecutable || defaults.ejecutable)}" placeholder="${escapeHtml(defaults.ejecutable)}">
                </label>
                <label>
                  <span>Servidor WCF</span>
                  <input data-field="wcf" type="text" maxlength="120" value="${escapeHtml(access.wcf || defaults.wcf)}" placeholder="192.168.1.4:1978">
                </label>
                <label>
                  <span>BASEDIR</span>
                  <input data-field="basedir" type="text" maxlength="32" value="${escapeHtml(access.basedir ?? defaults.basedir)}">
                </label>
                <label>
                  <span>Compañía</span>
                  <input data-field="compania" type="text" maxlength="32" value="${escapeHtml(access.compania ?? defaults.compania)}">
                </label>
                <label class="ExternalAccessCheck">
                  <input data-field="modo_completo" type="checkbox" ${access.modo_completo ? 'checked' : ''}>
                  <span>Modo completo <code>/F</code></span>
                </label>
                <div class="ExternalCommandPreview" data-command-preview></div>
              `
              : ''
          }
          <label class="ExternalAccessNotes">
            <span>Notas</span>
            <input data-field="notas" type="text" maxlength="500" value="${escapeHtml(access.notas || '')}" placeholder="Empresa, ambiente, observaciones">
          </label>
        </div>
      </article>
    `;
  }).join('');
  target.querySelectorAll('[data-external-system="SYSPRO"]').forEach((card) => {
    const updatePreview = () => {
      const field = (name) => card.querySelector(`[data-field="${name}"]`);
      const preview = card.querySelector('[data-command-preview]');
      if (!preview) return;
      const executable = field('ejecutable')?.value.trim() || 'C:\\SYSPRO61\\BASE\\IMPCSC.EXE';
      const wcf = field('wcf')?.value.trim() || '';
      const basedir = field('basedir')?.value.trim() || '';
      const oper = field('usuario_externo')?.value.trim() || '<usuario>';
      const passwordField = field('clave_externa');
      const hasSavedPassword = card.dataset.configured === 'true';
      const pass = (passwordField?.value || hasSavedPassword) ? '••••••••' : '<contraseña>';
      const compania = field('compania')?.value.trim() || '';
      const parts = [executable];
      if (wcf) parts.push(`/WCF=${wcf}`);
      if (basedir) parts.push(`/BASEDIR=${basedir}`);
      parts.push(`/oper=${oper}`);
      parts.push(`/pass=${pass}`);
      if (compania) parts.push(`/comp=${compania}`);
      if (field('modo_completo')?.checked) parts.push('/F');
      preview.textContent = parts.join(' ');
    };
    card.querySelectorAll('input').forEach((input) => {
      input.addEventListener('input', updatePreview);
      input.addEventListener('change', updatePreview);
    });
    updatePreview();
  });
  target.querySelectorAll('[data-reveal-external]').forEach((button) => {
    button.addEventListener('click', async () => {
      const card = button.closest('[data-external-system]');
      const passwordInput = card?.querySelector('[data-field="clave_externa"]');
      if (!card || !passwordInput) return;
      try {
        await ensureSession();
        const userId = Number(document.getElementById('userForm').elements.usuario_id.value);
        const payload = await fetchJson(
          `/api/usuarios/${userId}/accesos-externos/${card.dataset.externalSystem}/clave`,
          { method: 'POST' }
        );
        passwordInput.type = 'text';
        passwordInput.value = payload.clave_externa || '';
        button.textContent = 'Visible';
        button.disabled = true;
      } catch (error) {
        showMessage(error.message, 'error');
      }
    });
  });
}

function collectExternalAccesses(form) {
  return Array.from(form.querySelectorAll('[data-external-system]')).flatMap((card) => {
    const field = (name) => card.querySelector(`[data-field="${name}"]`)?.value || '';
    const payload = {
      usuario_externo: field('usuario_externo').trim(),
      clave_externa: field('clave_externa'),
      perfil: field('perfil').trim(),
      url_acceso: field('url_acceso').trim(),
      notas: field('notas').trim(),
      ejecutable: field('ejecutable').trim(),
      wcf: field('wcf').trim(),
      basedir: field('basedir').trim(),
      compania: field('compania').trim(),
      modo_completo: Boolean(card.querySelector('[data-field="modo_completo"]')?.checked),
      estado: field('estado')
    };
    const hasData = payload.usuario_externo || payload.clave_externa || payload.perfil || payload.notas;
    if (!hasData && card.dataset.configured !== 'true') return [];
    return [{ sistema: card.dataset.externalSystem, payload }];
  });
}

function escapeHtml(value) {
  return String(value ?? '').replace(/[&<>"']/g, (char) => ({
    '&': '&amp;',
    '<': '&lt;',
    '>': '&gt;',
    '"': '&quot;',
    "'": '&#39;'
  })[char]);
}

function initialsFromName(name) {
  const parts = String(name ?? '').trim().split(/\s+/).filter(Boolean);
  if (parts.length === 0) {
    return 'U';
  }
  return parts.map((part) => part[0] || '').join('').slice(0, 2).toUpperCase();
}

function isValidEmail(value) {
  return /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(String(value ?? '').trim());
}

function isValidCode(value) {
  return /^[A-Z0-9_]{2,64}$/.test(String(value ?? '').trim());
}

function showMessage(message, tone = 'info') {
  let box = document.getElementById('formMessage');
  if (!box) {
    box = document.createElement('div');
    box.id = 'formMessage';
    box.className = 'FormMessage';
    box.setAttribute('role', 'status');
    box.setAttribute('aria-live', 'polite');
    box.setAttribute('aria-atomic', 'true');
    document.body.appendChild(box);
  }
  box.className = `FormMessage ${tone}`;
  box.textContent = message;
  box.hidden = false;
  window.clearTimeout(showMessage._timer);
  showMessage._timer = window.setTimeout(() => {
    box.hidden = true;
  }, 3200);
}

function setLoginError(message = '') {
  const node = document.getElementById('loginError');
  if (node) {
    node.textContent = message;
  }
}

function clearLoginError() {
  setLoginError('');
}

function setDialogError(elementId, message = '') {
  const node = document.getElementById(elementId);
  if (node) {
    node.textContent = message;
  }
}

function safeReturnTarget() {
  const returnTo = new URLSearchParams(window.location.search).get('return_to');
  if (!returnTo || !returnTo.startsWith('/') || returnTo.startsWith('//')) {
    return '';
  }
  const target = new URL(returnTo, window.location.origin);
  return target.origin === window.location.origin ? target.toString() : '';
}

function finishAuthentication() {
  const target = safeReturnTarget();
  if (target) {
    window.location.assign(target);
    return true;
  }
  return false;
}

function openChangePasswordDialog() {
  const form = document.getElementById('changePasswordForm');
  if (!form) return;
  form.reset();
  clearValidationState(form);
  setDialogError('changePasswordError', '');
  openDialog('changePasswordDialog');
}

function openCredentialCodeDialog() {
  const form = document.getElementById('credentialCodeForm');
  if (!form) return;
  const loginForm = document.getElementById('loginForm');
  const loginEmail = loginForm?.querySelector('[name="usuario"]')?.value || '';
  form.reset();
  clearValidationState(form);
  if (loginEmail.includes('@')) {
    form.elements.correo.value = loginEmail.trim();
  }
  setDialogError('credentialCodeError', '');
  closeDialogs();
  openDialog('credentialCodeDialog');
}

function clearValidationState(form) {
  form.querySelectorAll('.is-invalid').forEach((field) => {
    field.classList.remove('is-invalid');
    field.removeAttribute('aria-invalid');
    field.setCustomValidity?.('');
  });
}

function markInvalid(field, message) {
  if (!field) {
    return;
  }
  field.classList.add('is-invalid');
  field.setAttribute('aria-invalid', 'true');
  if (message) {
    field.setCustomValidity?.(message);
    field.reportValidity?.();
  }
}

function firstField(form, selector) {
  return form.querySelector(selector);
}

function watchValidationFields(form) {
  form.querySelectorAll('input, select, textarea').forEach((field) => {
    field.addEventListener('input', () => {
      field.classList.remove('is-invalid');
      field.removeAttribute('aria-invalid');
      field.setCustomValidity?.('');
    });
    field.addEventListener('change', () => {
      field.classList.remove('is-invalid');
      field.removeAttribute('aria-invalid');
      field.setCustomValidity?.('');
    });
  });
}

function openDialog(id) {
  const dialog = document.getElementById(id);
  if (dialog && typeof dialog.showModal === 'function') {
    if (id === 'loginDialog') {
      clearLoginError();
    }
    if (!dialog.open) {
      dialog.showModal();
    }
    if (id === 'loginDialog') {
      window.setTimeout(() => {
        const form = document.getElementById('loginForm');
        const target = form?.querySelector('[name="usuario"]');
        target?.focus();
        target?.select?.();
      }, 0);
    }
    syncLoginOnlyState();
  }
}

function closeDialogs() {
  document.querySelectorAll('dialog.PortalDialog[open]').forEach((dialog) => dialog.close());
  syncLoginOnlyState();
}

function syncLoginOnlyState() {
  const hasOpenLoginDialog = Boolean(document.querySelector('dialog.LoginDialog[open]'));
  document.body.classList.toggle('LoginOnly', hasOpenLoginDialog);
}

async function fetchJson(url, options = {}) {
  const requestOptions = { ...options };
  const headers = new Headers(requestOptions.headers || {});
  requestOptions.credentials = 'same-origin';
  const method = String(requestOptions.method || 'GET').toUpperCase();
  if (['POST', 'PUT', 'PATCH', 'DELETE'].includes(method)) {
    const csrf = document.cookie
      .split('; ')
      .find((row) => row.startsWith('plataforma_csrf='));
    if (csrf) {
      headers.set('X-CSRF-Token', decodeURIComponent(csrf.split('=').slice(1).join('=')));
    }
  }
  requestOptions.headers = headers;
  const response = await fetch(url, requestOptions);
  if (!response.ok) {
    let detail = `Request failed: ${response.status}`;
    try {
      const payload = await response.json();
      if (payload?.error?.message) {
        detail = String(payload.error.message);
      } else if (payload?.detail) {
        detail = String(payload.detail);
      }
    } catch (error) {
      void error;
    }
    const requestError = new Error(detail);
    requestError.status = response.status;
    throw requestError;
  }
  return response.json();
}

async function ensureSession() {
  try {
    return await fetchJson('/api/auth/session');
  } catch (error) {
    if (error.status === 401) {
      openDialog('loginDialog');
    }
    throw error;
  }
}

function renderClock() {
  const now = new Date();
  const time = now.toLocaleTimeString('es-EC', { hour: '2-digit', minute: '2-digit', hour12: true }).toUpperCase();
  const date = now.toLocaleDateString('es-EC', { day: '2-digit', month: '2-digit', year: 'numeric' });
  const day = now.toLocaleDateString('es-EC', { weekday: 'long' });
  state.clock = {
    time,
    date,
    day: day.charAt(0).toUpperCase() + day.slice(1)
  };
  const timeNode = document.getElementById('clockValue');
  const dateNode = document.getElementById('clockDate');
  const dayNode = document.getElementById('clockDay');
  if (timeNode) timeNode.textContent = state.clock.time;
  if (dateNode) dateNode.textContent = state.clock.date;
  if (dayNode) dayNode.textContent = state.clock.day;
}

function renderKpis(data) {
  const target = document.getElementById('kpiGrid');
  const values = {
    usuarios_totales: data.usuarios_totales,
    roles_creados: data.roles_creados,
    modulos: data.modulos,
    sesiones_activas: data.sesiones_activas,
    portales: data.portales,
    clock: state.clock
  };

  target.innerHTML = state.baseKpis.map((kpi) => `
    <article class="${kpi.cls}">
      ${
        kpi.key === 'clock'
          ? `
            <div class="KPIClock">
              <div class="ClockTitle">${escapeHtml(kpi.title)}</div>
              <div class="ClockTime" id="clockValue">${escapeHtml(values.clock.time || '09:45 AM')}</div>
              <div class="ClockDate" id="clockDate">${escapeHtml(values.clock.date || kpi.detail)}</div>
              <div class="ClockDay" id="clockDay">${escapeHtml(values.clock.day || kpi.trend)}</div>
            </div>
          `
          : `
            <div class="KPIHeader">
              <div class="KPIIcono ${kpi.tone}">${kpi.icon}</div>
            </div>
            <div class="KPITitulo">${escapeHtml(kpi.title)}</div>
            <div class="KPIValor">${escapeHtml(values[kpi.key] ?? '0')}</div>
            <div class="KPIDetalle">${escapeHtml(kpi.detail)}</div>
            <div class="KPITrend">${escapeHtml(kpi.trend)}</div>
            <div class="Sparkline"></div>
          `
      }
    </article>
  `).join('');
}

function renderUsers(list) {
  const target = document.getElementById('usersTable');
  target.innerHTML = list.map((user) => `
    <tr>
      <td>
        <div class="UserIdentityCell">
          <div class="UserAvatarMini">${initialsFromName(user.nombre)}</div>
          <div>
            <div class="UserName">${escapeHtml(user.nombre)}</div>
            <div class="UserSlug">@${escapeHtml(user.usuario_login || String(user.correo || '').split('@')[0])}</div>
          </div>
          <button class="BotonEditarUsuario BotonEditarInline" type="button" data-edit-user-id="${escapeHtml(user.id)}">Editar</button>
        </div>
      </td>
      <td>${escapeHtml(user.correo)}</td>
      <td><span class="TagRol">${escapeHtml(user.rol)}</span></td>
      <td>
        <div class="ModuleAccessTags">
          ${
            (user.accesos_modulos || []).some((access) => access.acceso)
              ? user.accesos_modulos
                  .filter((access) => access.acceso)
                  .map(
                    (access) =>
                      `<span class="ModuleAccessChip" title="${escapeHtml(access.nombre)}">${escapeHtml(access.nombre)}</span>`
                  )
                  .join('')
              : '<span class="ModuleAccessEmpty">Sin módulos</span>'
          }
        </div>
      </td>
      <td>
        <div class="ExternalAccessTags">
          ${
            (user.accesos_externos || []).length
              ? user.accesos_externos
                  .map(
                    (access) =>
                      `<span class="ExternalAccessChip" title="${escapeHtml(access.usuario_externo || access.nombre)}">${escapeHtml(access.nombre)}</span>`
                  )
                  .join('')
              : '<span class="ExternalAccessEmpty">Sin accesos</span>'
          }
        </div>
      </td>
      <td>${user.estado === 'ACTIVO' ? '<span class="TagEstadoActivo">Activo</span>' : '<span class="TagEstadoInactivo">Inactivo</span>'}</td>
      <td>${escapeHtml(user.ultimo_acceso || '-')}</td>
    </tr>
  `).join('');
  target.querySelectorAll('[data-edit-user-id]').forEach((button) => {
    button.addEventListener('click', () => {
      const user = state.users.find(
        (item) => Number(item.id) === Number(button.dataset.editUserId)
      );
      if (user) openUserDialog(user);
    });
  });
  const footer = document.getElementById('usersCountFooter');
  if (footer) footer.textContent = `Mostrando ${list.length} usuario(s)`;
}

function renderUserModuleAccess(selectedCodes = []) {
  const target = document.getElementById('userModuleAccess');
  if (!target) return;
  const selected = new Set((selectedCodes || []).map((code) => String(code).toUpperCase()));
  const catalog = Array.isArray(state.moduleCatalog) ? state.moduleCatalog : [];
  target.innerHTML = catalog.length
    ? catalog
        .map(
          (module) => `
            <label class="ModuleAccessOption" title="${escapeHtml(module.portal_nombre || module.nombre)}">
              <input
                type="checkbox"
                name="modulos_permitidos"
                value="${escapeHtml(module.codigo)}"
                ${selected.has(String(module.codigo).toUpperCase()) ? 'checked' : ''}
              >
              <span>${escapeHtml(module.nombre)}</span>
            </label>
          `
        )
        .join('')
    : '<span class="FieldHint">No hay módulos configurados.</span>';
}

async function openUserDialog(user = null) {
  const form = document.getElementById('userForm');
  if (!form) return;
  if (!state.moduleCatalog.length) {
    try {
      state.moduleCatalog = await fetchJson('/api/modulos-acceso');
    } catch (error) {
      console.error(error);
    }
  }
  form.reset();
  clearValidationState(form);
  const isEdit = Boolean(user);
  form.elements.usuario_id.value = isEdit ? String(user.id) : '';
  form.elements.usuario_login.value = isEdit ? user.usuario_login || '' : '';
  form.elements.nombre.value = isEdit ? user.nombre || '' : '';
  form.elements.correo.value = isEdit ? user.correo || '' : '';
  form.elements.cargo.value = isEdit ? user.cargo || '' : '';
  form.elements.estado.value = isEdit ? user.estado || 'ACTIVO' : 'ACTIVO';
  form.elements.must_change_password.checked = isEdit
    ? Boolean(user.must_change_password)
    : false;
  form.elements.password_plain.value = '';
  form.elements.password_plain.required = !isEdit;
  const accessibleCodes = isEdit
    ? (user.accesos_modulos || [])
        .filter((access) => access.acceso)
        .map((access) => access.codigo)
    : [];
  renderUserModuleAccess(accessibleCodes);
  const credentialSection = document.getElementById('credentialActionSection');
  if (credentialSection) credentialSection.hidden = !isEdit;
  const credentialStatus = document.getElementById('credentialCodeStatus');
  if (credentialStatus) {
    credentialStatus.textContent = '';
    credentialStatus.classList.remove('is-error');
  }
  document.getElementById('userDialogTitle').textContent = isEdit
    ? 'Editar usuario'
    : 'Crear usuario';
  document.getElementById('userDialogSubtitle').textContent = isEdit
    ? 'Edita usuario, correo, contraseña, vistos de acceso y credenciales externas.'
    : 'Alta directa del usuario para el portal madre.';
  document.getElementById('userSubmitButton').textContent = isEdit
    ? 'Guardar cambios'
    : 'Guardar usuario';
  renderExternalAccessFields();
  openDialog('userDialog');
  if (isEdit) {
    try {
      await ensureSession();
      const accesses = await fetchJson(`/api/usuarios/${user.id}/accesos-externos`);
      renderExternalAccessFields(accesses);
    } catch (error) {
      showMessage(error.message, 'error');
    }
  }
}

function renderRoles(list) {
  const target = document.getElementById('rolesList');
  if (!target) return;
  target.innerHTML = list.map((role) => `
    <div class="ItemRolSistema">
      <div class="IconoRolSistema">${initialsFromName(role.nombre)}</div>
      <div>
        <div class="NombreRolSistema">${escapeHtml(role.nombre)}</div>
        <div class="DescripcionRolSistema">${escapeHtml(role.descripcion || '')}</div>
      </div>
      <div class="ContadorUsuariosRol">${escapeHtml(role.usuarios)}</div>
    </div>
  `).join('');
}

function renderGroups(list) {
  const target = document.getElementById('groupsList');
  if (!target) return;
  target.innerHTML = list.map((group) => `
    <div class="ItemRolSistema">
      <div class="IconoRolSistema">${initialsFromName(group.nombre)}</div>
      <div>
        <div class="NombreRolSistema">${escapeHtml(group.nombre)}</div>
        <div class="DescripcionRolSistema">${escapeHtml(group.descripcion || '')}</div>
      </div>
      <div class="ContadorUsuariosRol">${escapeHtml(group.usuarios)}</div>
    </div>
  `).join('');
}

function renderMenus(list) {
  const target = document.getElementById('menusTable');
  if (!target) return;
  target.innerHTML = list.map((menu) => `
    <tr>
      <td>${escapeHtml(menu.codigo)}</td>
      <td>${escapeHtml(menu.nombre)}</td>
      <td>${escapeHtml(menu.portal || '-')}</td>
      <td>${escapeHtml(menu.modulo || '-')}</td>
      <td>${escapeHtml(menu.orden)}</td>
      <td>${menu.estado === 'ACTIVO' ? '<span class="TagEstadoActivo">Activo</span>' : '<span class="TagEstadoInactivo">Inactivo</span>'}</td>
    </tr>
  `).join('');
}

function renderPermissions(data) {
  const headers = document.getElementById('permissionHeaders');
  const body = document.getElementById('permissionMatrix');
  if (!headers || !body) return;

  const portalHeaders = Array.isArray(data?.headers) ? data.headers : [];
  headers.innerHTML = portalHeaders.map((col) => `<th>${escapeHtml(col)}</th>`).join('');

  body.innerHTML = (data?.rows || []).map((item) => `
    <tr>
      <td>${escapeHtml(item.module)}</td>
      ${(item.cells || []).map((permiso) => `
        <td class="PermissionCell">
          <span class="PermissionBadge ${
            permiso === 'PERMITIDO'
              ? 'permitido'
              : permiso === 'SOLO_LECTURA'
                ? 'lectura'
                : 'denegado'
          }" title="${escapeHtml(permiso === 'PERMITIDO' ? 'Con acceso' : permiso === 'SOLO_LECTURA' ? 'Solo lectura' : 'Sin acceso')}">
            ${permiso === 'PERMITIDO' ? '✓' : permiso === 'SOLO_LECTURA' ? '◐' : '✕'}
          </span>
        </td>
      `).join('')}
    </tr>
  `).join('');
}

function renderActivity(list) {
  const target = document.getElementById('activityTable');
  target.innerHTML = list.map((item) => `
    <tr>
      <td>${escapeHtml(item.fecha_hora)}</td>
      <td>${escapeHtml(item.usuario || 'Sistema')}</td>
      <td>${escapeHtml(item.accion)}</td>
      <td>${escapeHtml(item.detalle || '-')}</td>
      <td>${escapeHtml(item.ip || '-')}</td>
    </tr>
  `).join('');
}

function renderActions() {
  const target = document.getElementById('quickActions');
  target.innerHTML = state.quickActions.map(([title, icon, subtitle]) => `
    <button class="ActionTile" type="button" aria-label="${escapeHtml(title)}">
      <div class="ActionTileIcon">${escapeHtml(icon)}</div>
      <div class="ActionTileTitle">${escapeHtml(title)}</div>
      <div class="ActionTileSubtitle">${escapeHtml(subtitle)}</div>
    </button>
  `).join('');
  target.querySelectorAll('.ActionTile').forEach((tile) => {
    tile.addEventListener('click', () => {
      const title = tile.querySelector('.ActionTileTitle')?.textContent || '';
      if (title === 'Crear usuario') openUserDialog();
      else if (title === 'Crear rol') openDialog('roleDialog');
      else if (title === 'Grupos') openDialog('groupDialog');
      else if (title === 'Asignar permisos' || title === 'Asignar accesos a portal') openDialog('assignmentDialog');
      else showMessage(`${title}: accion pendiente de UI detallada`, 'success');
    });
  });
}

function applySearch() {
  const globalInput = document.getElementById('globalSearch');
  const panelInput = document.getElementById('userPanelSearch');
  const stateFilter = document.getElementById('userStateFilter');
  const apply = () => {
    const query = `${globalInput.value} ${panelInput.value}`.trim().toLowerCase();
    const stateValue = stateFilter.value;
    const filtered = state.users.filter((u) =>
      (stateValue === 'TODOS' || u.estado === stateValue) &&
      [u.nombre, u.correo, u.rol, u.portal, u.estado].some((value) => String(value || '').toLowerCase().includes(query))
    );
    renderUsers(filtered);
  };
  globalInput.oninput = apply;
  panelInput.oninput = apply;
  stateFilter.onchange = apply;
}

function fillSelect(select, items, valueKey, labelKey, placeholder) {
  const options = [];
  if (placeholder) {
    options.push(`<option value="">${escapeHtml(placeholder)}</option>`);
  }
  options.push(...items.map((item) => `<option value="${escapeHtml(item[valueKey])}">${escapeHtml(item[labelKey])}</option>`));
  select.innerHTML = options.join('');
}

function populateAssignmentControls() {
  const userSelect = document.getElementById('assignmentUserSelect');
  const roleSelect = document.getElementById('assignmentRoleSelect');
  const groupSelect = document.getElementById('assignmentGroupSelect');
  const optionSelect = document.getElementById('permissionOptionSelect');
  if (!userSelect || !roleSelect || !groupSelect) return;
  fillSelect(userSelect, state.users, 'id', 'nombre', 'Selecciona un usuario');
  fillSelect(roleSelect, state.roles, 'id', 'nombre', 'Selecciona un rol');
  fillSelect(groupSelect, state.groups, 'id', 'nombre', 'Selecciona un grupo');
  if (optionSelect) {
    fillSelect(optionSelect, state.options, 'id', 'nombre', 'Selecciona una opcion');
  }
}

function applyModuleAccess(context) {
  const accessMap = new Map(
    (context?.accesos || []).map((access) => [access.codigo, access])
  );
  const canManage = (code) => accessMap.get(code)?.puede_gestionar === true;
  const bindings = {
    createUserBtn: 'OP_USERS',
    sendCredentialCodeBtn: 'OP_USERS',
    assignRoleBtn: 'OP_USERS',
    removeRoleBtn: 'OP_USERS',
    assignGroupBtn: 'OP_USERS',
    removeGroupBtn: 'OP_USERS',
    createRoleBtn: 'OP_ROLES',
    assignPermissionBtn: 'OP_ROLES',
    removePermissionBtn: 'OP_ROLES'
  };
  Object.entries(bindings).forEach(([elementId, permission]) => {
    const button = document.getElementById(elementId);
    if (button) button.disabled = !canManage(permission);
  });
}

async function submitJson(url, payload, method = 'POST') {
  await ensureSession();
  await fetchJson(url, {
    method,
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload)
  });
  showMessage('Operacion completada', 'success');
  await main();
}

function bindForms() {
  document.querySelectorAll('[data-close-dialog]').forEach((button) => {
    button.addEventListener('click', closeDialogs);
  });
  document.querySelectorAll('dialog.PortalDialog').forEach((dialog) => {
    dialog.addEventListener('close', syncLoginOnlyState);
  });
  document.getElementById('loginDialog')?.addEventListener('cancel', (event) => {
    event.preventDefault();
  });

  [
    document.getElementById('loginForm'),
    document.getElementById('changePasswordForm'),
    document.getElementById('credentialCodeForm'),
    document.getElementById('userForm'),
    document.getElementById('roleForm'),
    document.getElementById('groupForm'),
    document.getElementById('assignmentForm')
  ].filter(Boolean).forEach(watchValidationFields);

  document.getElementById('securityBtn').onclick = () => openDialog('loginDialog');
  document.getElementById('openCredentialCodeBtn').onclick = openCredentialCodeDialog;
  document.getElementById('closeCredentialCodeBtn').onclick = () => {
    closeDialogs();
    openDialog('loginDialog');
  };
  document.getElementById('sendCredentialCodeBtn').onclick = async () => {
    const form = document.getElementById('userForm');
    const usuarioId = Number(form?.elements.usuario_id.value || 0);
    const status = document.getElementById('credentialCodeStatus');
    if (!usuarioId || !status) return;
    status.textContent = 'Enviando código al correo...';
    status.classList.remove('is-error');
    try {
      await ensureSession();
      const result = await fetchJson(`/api/usuarios/${usuarioId}/credencial/codigo`, {
        method: 'POST'
      });
      status.textContent = `Código enviado a ${result.correo}. Vence en ${result.expira_minutos} minutos.`;
    } catch (error) {
      console.error(error);
      status.textContent = error.message;
      status.classList.add('is-error');
    }
  };
  const closeCurrentPortal = () => {
    if (window.PlatformModuleBridge?.closeModule) {
      window.PlatformModuleBridge.closeModule();
    } else {
      window.location.assign('/portal-corporativo/');
    }
  };
  document.getElementById('closeModuleBtn').onclick = closeCurrentPortal;
  document.getElementById('railClosePortalBtn').onclick = closeCurrentPortal;
  document.getElementById('openLoginBtn').onclick = async () => {
    try {
      await fetchJson('/api/auth/session');
      await fetchJson('/api/auth/logout', { method: 'POST' });
      showMessage('Sesion cerrada', 'success');
      openDialog('loginDialog');
    } catch (error) {
      console.error(error);
      openDialog('loginDialog');
    }
  };
  document.getElementById('createUserBtn').onclick = () => openUserDialog();
  document.getElementById('createRoleBtn').onclick = () => openDialog('roleDialog');
  document.querySelectorAll('.MenuGruposSeguridad, .MenuPortalesModulos, .MenuAuditoria').forEach((item) => {
    item.addEventListener('click', () => openDialog('assignmentDialog'));
  });

  document.getElementById('loginForm').onsubmit = async (event) => {
    event.preventDefault();
    const form = event.currentTarget;
    const submitButton = form.querySelector('[type="submit"]');
    clearLoginError();
    try {
      clearValidationState(form);
      const formData = new FormData(form);
      const usuario = String(formData.get('usuario') || '').trim().toLowerCase();
      const password = String(formData.get('password') || '');
      if (
        usuario.length < 2 ||
        (usuario.includes('@') && !isValidEmail(usuario))
      ) {
        markInvalid(firstField(form, '[name="usuario"]'), 'Ingresa un usuario o correo valido.');
        setLoginError('Ingresa un usuario o correo valido.');
        return;
      }
      if (password.length < 6) {
        markInvalid(firstField(form, '[name="password"]'), 'Ingresa una password valida.');
        setLoginError('Ingresa una password valida.');
        return;
      }
      if (submitButton) {
        submitButton.disabled = true;
        submitButton.textContent = 'Ingresando...';
      }
      const login = await fetchJson('/api/auth/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ usuario, password })
      });
      clearLoginError();
      closeDialogs();
      if (login.must_change_password) {
        openChangePasswordDialog();
        return;
      }
      showMessage(`Sesion iniciada como ${login.nombre}`, 'success');
      if (finishAuthentication()) return;
      const context = await fetchJson('/api/portal/contexto');
      const canManageAccess = (context.portales || []).some(
        (portal) => portal.codigo === 'ACCESOS'
      );
      if (!canManageAccess) {
        window.location.assign('/portal-corporativo/');
        return;
      }
      await main();
    } catch (error) {
      console.error(error);
      setLoginError(error.message || 'No se pudo iniciar sesion.');
    } finally {
      if (submitButton) {
        submitButton.disabled = false;
        submitButton.textContent = 'Ingresar al portal';
      }
    }
  };

  document.getElementById('changePasswordForm').onsubmit = async (event) => {
    event.preventDefault();
    const form = event.currentTarget;
    const submitButton = form.querySelector('[type="submit"]');
    setDialogError('changePasswordError', '');
    clearValidationState(form);
    const formData = new FormData(form);
    const passwordNueva = String(formData.get('password_nueva') || '');
    const passwordConfirm = String(formData.get('password_confirm') || '');
    if (passwordNueva.length < 8) {
      markInvalid(firstField(form, '[name="password_nueva"]'), 'La contraseña debe tener al menos 8 caracteres.');
      setDialogError('changePasswordError', 'La contraseña debe tener al menos 8 caracteres.');
      return;
    }
    if (passwordNueva !== passwordConfirm) {
      markInvalid(firstField(form, '[name="password_confirm"]'), 'Las contraseñas no coinciden.');
      setDialogError('changePasswordError', 'Las contraseñas no coinciden.');
      return;
    }
    try {
      if (submitButton) {
        submitButton.disabled = true;
        submitButton.textContent = 'Guardando...';
      }
      await fetchJson('/api/auth/change-password', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ password_nueva: passwordNueva })
      });
      closeDialogs();
      showMessage('Contraseña actualizada', 'success');
      if (!finishAuthentication()) {
        window.location.assign('/portal-corporativo/');
      }
    } catch (error) {
      console.error(error);
      setDialogError('changePasswordError', error.message || 'No se pudo cambiar la contraseña.');
    } finally {
      if (submitButton) {
        submitButton.disabled = false;
        submitButton.textContent = 'Guardar nueva contraseña';
      }
    }
  };

  document.getElementById('credentialCodeForm').onsubmit = async (event) => {
    event.preventDefault();
    const form = event.currentTarget;
    const submitButton = form.querySelector('[type="submit"]');
    setDialogError('credentialCodeError', '');
    clearValidationState(form);
    const formData = new FormData(form);
    const correo = String(formData.get('correo') || '').trim().toLowerCase();
    const codigo = String(formData.get('codigo') || '').trim();
    const passwordNueva = String(formData.get('password_nueva') || '');
    if (!isValidEmail(correo)) {
      markInvalid(firstField(form, '[name="correo"]'), 'Ingresa un correo válido.');
      setDialogError('credentialCodeError', 'Ingresa un correo válido.');
      return;
    }
    if (!/^\d{6}$/.test(codigo)) {
      markInvalid(firstField(form, '[name="codigo"]'), 'El código debe tener 6 dígitos.');
      setDialogError('credentialCodeError', 'El código debe tener 6 dígitos.');
      return;
    }
    if (passwordNueva.length < 8) {
      markInvalid(firstField(form, '[name="password_nueva"]'), 'La contraseña debe tener al menos 8 caracteres.');
      setDialogError('credentialCodeError', 'La contraseña debe tener al menos 8 caracteres.');
      return;
    }
    try {
      if (submitButton) {
        submitButton.disabled = true;
        submitButton.textContent = 'Validando...';
      }
      await fetchJson('/api/auth/credential-code', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ correo, codigo, password_nueva: passwordNueva })
      });
      closeDialogs();
      showMessage('Credencial actualizada. Ya puedes iniciar sesión.', 'success');
      const loginForm = document.getElementById('loginForm');
      if (loginForm) {
        loginForm.elements.usuario.value = correo;
        loginForm.elements.password.value = '';
      }
      openDialog('loginDialog');
    } catch (error) {
      console.error(error);
      setDialogError('credentialCodeError', error.message || 'No se pudo validar el código.');
    } finally {
      if (submitButton) {
        submitButton.disabled = false;
        submitButton.textContent = 'Cambiar contraseña';
      }
    }
  };

  document.getElementById('userForm').onsubmit = async (event) => {
    event.preventDefault();
    try {
      const form = event.currentTarget;
      clearValidationState(form);
      const formData = new FormData(form);
      const usuarioId = Number(formData.get('usuario_id') || 0);
      const usuarioLogin = String(formData.get('usuario_login') || '').trim().toLowerCase();
      const nombre = String(formData.get('nombre') || '').trim();
      const correo = String(formData.get('correo') || '').trim().toLowerCase();
      const cargo = String(formData.get('cargo') || '').trim();
      const estado = String(formData.get('estado') || 'ACTIVO').trim();
      const passwordPlain = String(formData.get('password_plain') || '');
      const mustChangePassword = Boolean(form.elements.must_change_password?.checked);
      const modulosPermitidos = Array.from(
        form.querySelectorAll('input[name="modulos_permitidos"]:checked')
      ).map((input) => input.value);
      if (!/^[a-z0-9][a-z0-9._-]{2,59}$/.test(usuarioLogin)) {
        markInvalid(
          firstField(form, '[name="usuario_login"]'),
          'El usuario debe tener entre 3 y 60 caracteres validos.'
        );
        showMessage('Ingresa un usuario valido para iniciar sesion.', 'error');
        return;
      }
      if (nombre.length < 2) {
        markInvalid(firstField(form, '[name="nombre"]'), 'Ingresa un nombre valido de al menos 2 caracteres.');
        showMessage('Ingresa un nombre valido de al menos 2 caracteres.', 'error');
        return;
      }
      if (!isValidEmail(correo)) {
        markInvalid(firstField(form, '[name="correo"]'), 'Ingresa un correo valido.');
        showMessage('Ingresa un correo valido.', 'error');
        return;
      }
      if ((!usuarioId && passwordPlain.length < 8) || (passwordPlain && passwordPlain.length < 8)) {
        markInvalid(
          firstField(form, '[name="password_plain"]'),
          'La contraseña debe tener al menos 8 caracteres.'
        );
        showMessage('La contraseña debe tener al menos 8 caracteres.', 'error');
        return;
      }
      const payload = {
        usuario_login: usuarioLogin,
        nombre,
        correo,
        cargo,
        estado,
        must_change_password: mustChangePassword,
        modulos_permitidos: modulosPermitidos
      };
      if (passwordPlain) payload.password_plain = passwordPlain;
      const externalAccesses = collectExternalAccesses(form);
      await ensureSession();
      const savedUser = await fetchJson(
        usuarioId ? `/api/usuarios/${usuarioId}` : '/api/usuarios',
        {
          method: usuarioId ? 'PUT' : 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify(payload)
        }
      );
      const targetUserId = Number(savedUser.id || usuarioId);
      for (const access of externalAccesses) {
        await fetchJson(
          `/api/usuarios/${targetUserId}/accesos-externos/${access.sistema}`,
          {
            method: 'PUT',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(access.payload)
          }
        );
      }
      showMessage(
        usuarioId ? 'Usuario y accesos externos actualizados' : 'Usuario creado',
        'success'
      );
      event.currentTarget.reset();
      closeDialogs();
      await main();
    } catch (error) {
      console.error(error);
      showMessage(error.message, 'error');
    }
  };

  document.getElementById('roleForm').onsubmit = async (event) => {
    event.preventDefault();
    try {
      const form = event.currentTarget;
      clearValidationState(form);
      const formData = new FormData(form);
      const codigo = String(formData.get('codigo') || '').trim().toUpperCase();
      const nombre = String(formData.get('nombre') || '').trim();
      const descripcion = String(formData.get('descripcion') || '').trim();
      const estado = String(formData.get('estado') || 'ACTIVO').trim();
      if (!isValidCode(codigo)) {
        markInvalid(firstField(form, '[name="codigo"]'), 'El codigo debe usar mayusculas, numeros o guion bajo.');
        showMessage('El codigo debe usar mayusculas, numeros o guion bajo.', 'error');
        return;
      }
      if (nombre.length < 2) {
        markInvalid(firstField(form, '[name="nombre"]'), 'Ingresa un nombre de rol valido.');
        showMessage('Ingresa un nombre de rol valido.', 'error');
        return;
      }
      await submitJson('/api/roles', { codigo, nombre, descripcion, estado });
      event.currentTarget.reset();
      closeDialogs();
    } catch (error) {
      console.error(error);
      showMessage(error.message, 'error');
    }
  };

  document.getElementById('groupForm').onsubmit = async (event) => {
    event.preventDefault();
    try {
      const form = event.currentTarget;
      clearValidationState(form);
      const formData = new FormData(form);
      const codigo = String(formData.get('codigo') || '').trim().toUpperCase();
      const nombre = String(formData.get('nombre') || '').trim();
      const descripcion = String(formData.get('descripcion') || '').trim();
      const estado = String(formData.get('estado') || 'ACTIVO').trim();
      if (!isValidCode(codigo)) {
        markInvalid(firstField(form, '[name="codigo"]'), 'El codigo debe usar mayusculas, numeros o guion bajo.');
        showMessage('El codigo debe usar mayusculas, numeros o guion bajo.', 'error');
        return;
      }
      if (nombre.length < 2) {
        markInvalid(firstField(form, '[name="nombre"]'), 'Ingresa un nombre de grupo valido.');
        showMessage('Ingresa un nombre de grupo valido.', 'error');
        return;
      }
      await submitJson('/api/grupos', { codigo, nombre, descripcion, estado });
      event.currentTarget.reset();
      closeDialogs();
    } catch (error) {
      console.error(error);
      showMessage(error.message, 'error');
    }
  };

  document.getElementById('assignRoleBtn').onclick = async () => {
    try {
      const usuarioId = Number(document.getElementById('assignmentUserSelect').value);
      const rolId = Number(document.getElementById('assignmentRoleSelect').value);
      if (!usuarioId || !rolId) {
        alert('Selecciona un usuario y un rol.');
        return;
      }
      await submitJson(`/api/usuarios/${usuarioId}/roles`, { rol_id: rolId });
    } catch (error) {
      console.error(error);
      showMessage(error.message, 'error');
    }
  };

  document.getElementById('removeRoleBtn').onclick = async () => {
    try {
      const usuarioId = Number(document.getElementById('assignmentUserSelect').value);
      const rolId = Number(document.getElementById('assignmentRoleSelect').value);
      if (!usuarioId || !rolId) {
        alert('Selecciona un usuario y un rol.');
        return;
      }
      await ensureSession();
      await fetchJson(`/api/usuarios/${usuarioId}/roles/${rolId}`, { method: 'DELETE' });
      showMessage('Rol desasignado', 'success');
      await main();
    } catch (error) {
      console.error(error);
      showMessage(error.message, 'error');
    }
  };

  document.getElementById('assignGroupBtn').onclick = async () => {
    try {
      const usuarioId = Number(document.getElementById('assignmentUserSelect').value);
      const grupoId = Number(document.getElementById('assignmentGroupSelect').value);
      if (!usuarioId || !grupoId) {
        alert('Selecciona un usuario y un grupo.');
        return;
      }
      await submitJson(`/api/usuarios/${usuarioId}/grupos`, { grupo_id: grupoId });
    } catch (error) {
      console.error(error);
      showMessage(error.message, 'error');
    }
  };

  document.getElementById('removeGroupBtn').onclick = async () => {
    try {
      const usuarioId = Number(document.getElementById('assignmentUserSelect').value);
      const grupoId = Number(document.getElementById('assignmentGroupSelect').value);
      if (!usuarioId || !grupoId) {
        alert('Selecciona un usuario y un grupo.');
        return;
      }
      await ensureSession();
      await fetchJson(`/api/usuarios/${usuarioId}/grupos/${grupoId}`, { method: 'DELETE' });
      showMessage('Grupo desasignado', 'success');
      await main();
    } catch (error) {
      console.error(error);
      showMessage(error.message, 'error');
    }
  };

  const selectedPermissionPrincipal = () => {
    const scope = document.getElementById('permissionScopeSelect').value;
    const control = {
      usuario: 'assignmentUserSelect',
      rol: 'assignmentRoleSelect',
      grupo: 'assignmentGroupSelect'
    }[scope];
    return {
      scope,
      principalId: Number(document.getElementById(control).value)
    };
  };

  document.getElementById('assignPermissionBtn').onclick = async () => {
    try {
      const { scope, principalId } = selectedPermissionPrincipal();
      const optionId = Number(document.getElementById('permissionOptionSelect').value);
      const permiso = document.getElementById('permissionValueSelect').value;
      if (!principalId || !optionId) {
        alert('Selecciona el principal y la opcion.');
        return;
      }
      await submitJson(
        `/api/permisos/${scope}/${principalId}/${optionId}`,
        { permiso },
        'PUT'
      );
    } catch (error) {
      console.error(error);
      showMessage(error.message, 'error');
    }
  };

  document.getElementById('removePermissionBtn').onclick = async () => {
    try {
      const { scope, principalId } = selectedPermissionPrincipal();
      const optionId = Number(document.getElementById('permissionOptionSelect').value);
      if (!principalId || !optionId) {
        alert('Selecciona el principal y la opcion.');
        return;
      }
      await ensureSession();
      await fetchJson(
        `/api/permisos/${scope}/${principalId}/${optionId}`,
        { method: 'DELETE' }
      );
      showMessage('Permiso retirado', 'success');
      await main();
    } catch (error) {
      console.error(error);
      showMessage(error.message, 'error');
    }
  };

  document.getElementById('notificationsBtn').onclick = () => showMessage('No hay notificaciones nuevas', 'success');
  document.querySelector('.MenuDashboard')?.addEventListener('click', () => {
    window.location.assign('/portal-corporativo/');
  });
}

async function main() {
  if (window.PlatformModuleBridge?.loadModuleContext) {
    state.moduleContext = await window.PlatformModuleBridge.loadModuleContext('ACCESOS');
    applyModuleAccess(state.moduleContext);
  }
  const session = await fetchJson('/api/auth/session');
  const requestedPasswordChange = new URLSearchParams(window.location.search).get('change_password') === '1';
  if (session.must_change_password || requestedPasswordChange) {
    openChangePasswordDialog();
    return;
  }
  document.body.classList.remove('is-auth-checking');
  syncLoginOnlyState();
  const [resumen, users, roles, groups, menus, options, permisos, activity, moduleCatalog] = await Promise.all([
    fetchJson('/api/dashboard/resumen'),
    fetchJson('/api/usuarios'),
    fetchJson('/api/roles'),
    fetchJson('/api/grupos'),
    fetchJson('/api/menus'),
    fetchJson('/api/opciones'),
    fetchJson('/api/permisos/matriz'),
    fetchJson('/api/logs/actividad'),
    fetchJson('/api/modulos-acceso')
  ]);

  state.users = users;
  state.roles = roles;
  state.groups = groups;
  state.menus = menus;
  state.options = options;
  state.permissions = permisos;
  state.activity = activity;
  state.moduleCatalog = moduleCatalog;

  const roleLabel = Array.isArray(session.roles) && session.roles.length
    ? session.roles.join(', ')
    : 'Sesion autenticada';
  const userName = session.nombre || 'Usuario';
  const headerName = document.getElementById('headerUserName');
  const headerRole = document.getElementById('headerUserRole');
  const footerUser = document.getElementById('footerCurrentUser');
  if (headerName) headerName.textContent = userName;
  if (headerRole) headerRole.textContent = session.cargo || roleLabel;
  if (footerUser) footerUser.textContent = `${userName} | ${roleLabel}`;

  renderClock();
  renderKpis(resumen);
  renderUsers(state.users);
  renderRoles(state.roles);
  renderGroups(state.groups);
  renderMenus(state.menus);
  renderPermissions(state.permissions);
  renderActivity(state.activity);
  renderActions();
  populateAssignmentControls();
  applySearch();

  window.clearInterval(state.clockInterval);
  state.clockInterval = window.setInterval(() => {
    renderClock();
  }, 1000);
}

bindForms();
main().catch((error) => {
  console.error(error);
  if (error.status === 401) {
    openDialog('loginDialog');
    return;
  }
  document.body.classList.remove('is-auth-checking');
  showMessage(error.message, 'error');
});
