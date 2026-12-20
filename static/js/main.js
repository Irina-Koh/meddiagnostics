/* Site interactions: available appointment slots and small UI helpers. */

document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('booking-form');
    if (form) {
        setupSlotPicker(form);
    }

    document.querySelectorAll('.alert-dismissible').forEach((alert) => {
        window.setTimeout(() => {
            const close = bootstrap.Alert.getOrCreateInstance(alert);
            close.close();
        }, 7000);
    });
});

function setupSlotPicker(form) {
    const dateInput = form.querySelector('#id_date');
    const doctorSelect = form.querySelector('#id_doctor');
    const timeInput = form.querySelector('#id_time');
    const help = form.querySelector('#time-help');
    if (!dateInput || !doctorSelect || !timeInput) {
        return;
    }

    const previousValue = timeInput.value;
    const select = document.createElement('select');
    select.id = 'id_time';
    select.name = 'time';
    select.className = 'form-control';
    select.setAttribute('aria-describedby', 'time-help');
    timeInput.replaceWith(select);

    const urlTemplate = form.dataset.timesUrl || '/appointments/times/0/0000-00-00/';

    async function loadSlots() {
        const date = dateInput.value;
        select.innerHTML = '';

        if (!date) {
            select.appendChild(new Option('Сначала выберите дату', ''));
            return;
        }

        select.appendChild(new Option('Загрузка свободных интервалов…', ''));
        select.disabled = true;

        const doctorId = doctorSelect.value || 0;
        const url = urlTemplate.replace('0/0000-00-00/', `${doctorId}/${date}/`);

        try {
            const response = await fetch(url, {headers: {'Accept': 'application/json'}});
            const data = await response.json();
            select.innerHTML = '';
            select.appendChild(new Option('Выберите время', ''));

            data.times.forEach((item) => {
                select.appendChild(new Option(item.label, item.value));
            });

            if (previousValue && data.times.some((item) => item.value === previousValue)) {
                select.value = previousValue;
            }

            if (help) {
                help.textContent = data.times.length
                    ? 'Доступные интервалы обновлены автоматически.'
                    : 'На выбранную дату свободного времени нет — выберите другую дату.';
            }
        } catch (error) {
            select.innerHTML = '';
            select.appendChild(new Option('Не удалось загрузить время', ''));
            if (help) {
                help.textContent = 'Попробуйте обновить страницу или позвоните нам.';
            }
        } finally {
            select.disabled = false;
        }
    }

    dateInput.addEventListener('change', loadSlots);
    doctorSelect.addEventListener('change', loadSlots);

    if (dateInput.value) {
        loadSlots();
    } else {
        select.appendChild(new Option('Сначала выберите дату', ''));
    }
}
