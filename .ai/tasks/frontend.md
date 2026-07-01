# TASK SPEC: Frontend

## 1. Что делаем

Берём существующий код из `frontend-Haiku-50/` и адаптируем под архитектуру из CLAUDE.md:

- Перекладываем файлы в `frontend/` с подпапками `css/`, `js/`
- Разделяем `script.js` на 3 модуля: `app.js`, `api.js`, `storage.js`
- Меняем логику генерации: вместо локальной → вызов бекенда `POST /api/generate`
- Меняем шкалу остроты: кнопка Wasabi → range slider (0–4)
- Меняем языки: 5 активных (ru/en/zh/ja/tr), заглушки убрать
- Меняем подсчёт слов: по пробелам и переносам, односимвольные токены игнорятся
- Увеличиваем историю с 8 до 100 записей
- Меняем ключ localStorage с `haiku50_history` на `haiku_history`
- Добавляем обработку бекенд-ошибок
- Кнопка Clear: активировать при наличии текста
- Splash-экран и дизайн — оставляем как есть

## 2. Структура после переноса

```
frontend/
├── index.html          # ← из frontend-Haiku-50/index.html (с правками)
├── css/
│   └── style.css       # ← из frontend-Haiku-50/styles.css (с правками под slider)
├── js/
│   ├── app.js          # UI: рендер-цикл, обработчики, инициализация
│   ├── api.js          # fetch /api/generate, обработка ответов/ошибок
│   └── storage.js      # localStorage: 100 записей, ключ haiku_history
└── bg.svg              # ← из frontend-Haiku-50/bg.svg
```

## 3. index.html — правки

### Подключение скриптов
Вместо одного `<script src="script.js">` — три модуля:
```html
<script src="js/storage.js" defer></script>
<script src="js/api.js" defer></script>
<script src="js/app.js" defer></script>
```
Порядок важен: storage → api → app (app зависит от обоих).

### Language card
Убрать заглушки. Заменить LANGS на 5 языков.

### Wasabi card
Заменить кнопку Wasabi на range slider:
```html
<section class="card wasabi-card">
  <label class="field-title" for="sharpness-slider">Sharpness</label>
  <input type="range" id="sharpness-slider" min="0" max="4" value="0" step="1">
  <div class="slider-labels">
    <span>Classic</span>
    <span>Chaos</span>
  </div>
  <div class="spice-label" id="spice-label">Sharpness: 0 — Classic</div>
</section>
```

## 4. app.js — Основной модуль UI

Берёт за основу существующий `script.js`, но:

**Что остаётся:**
- Состояние (state) и render-цикл
- Рендеры: `renderEmpty`, `renderLoading`, `renderDone`, `renderHistory`
- Splash-screen анимация
- Вёрстка для empty/loading/done состояний

**Что меняется:**

### 4.1 State

```js
const state = {
  keywords: "",
  lang: "",         // код: "ru", "en", "zh", "ja", "tr"
  sharpness: 0,     // 0–4 (вместо spice 0–6)
  resultState: "empty",  // empty | loading | error | done
  errorMsg: "",
  lines: [],
  history: [],      // до 100 записей
};
```

### 4.2 Languages (вместо LANGS)

```js
const LANGS = [
  { code: "ru", label: "Русский" },
  { code: "en", label: "English" },
  { code: "zh", label: "中文" },
  { code: "ja", label: "日本語" },
  { code: "tr", label: "Türkçe" },
];
```

Без `disabled`, без `native`, без заглушек.

### 4.3 Sharpness (вместо SPICE)

Уровни (для отображения в UI, не в JS-коде, а в HTML/Slider лейблах):

```js
const SHARPNESS_LABELS = [
  "Classic",
  "Modern",
  "Ironic",
  "Absurd",
  "Chaos",
];
```

### 4.4 Подсчёт слов (функция `phrases()` → `countSignificantWords()`)

```js
function countSignificantWords(text) {
  // Разделить по пробелам и переносам строк
  // Отфильтровать: длина >= 2 символов
  // Вернуть количество значимых слов
}
```

Проверка: `if (count < 3)` → error, `if (count > 7)` → error.

### 4.5 Генерация (вместо вызова `offlineHaiku` / `window.claude`)

```js
async function generate() {
  if (state.resultState === "loading") return;

  // 1. Валидация
  // 2. state.resultState = "loading"; render();
  // 3. Вызов api.generateHaiku(keywords, lang, sharpness)
  // 4. Успех → renderDone()
  // 5. Ошибка → renderError()
  // 6. Сохранить в историю
}
```

### 4.6 События

- `keywords input` → обновление state + renderKeywords
- `sharpness-slider input` → обновление state.sharpness + renderWasabi (переименовать в renderSharpness)
- `clear-button click` → очистка state.keywords + render
- `generate-button click` → generate()
- `language-button click` → открыть/закрыть меню (как сейчас)

### 4.7 renderSharpness (вместо renderWasabi)

```js
function renderSharpness() {
  // Обновить значение slider (если изменилось программно)
  // Обновить spice-label: "Sharpness: 2 — Ironic"
  // Подсветить label если > 0
}
```

## 5. api.js — Модуль вызовов к бекенду

```js
const API = (() => {
  async function generateHaiku(keywords, language, sharpness) {
    // POST /api/generate
    // Body: { keywords, language, sharpness }
    // 
    // Успех (200) → { haiku, language, sharpness }
    // Ошибка сети → бросает NetworkError
    // Ошибка API → бросает ApiError(code, detail, status)
    //
    // Все throw вверх, app.js ловит и рендерит ошибку
  }

  return { generateHaiku };
})();
```

### Обработка ошибок

```js
class ApiError extends Error {
  constructor(code, detail, status) {
    super(detail);
    this.code = code;
    this.status = status;
  }
}
```

Маппинг HTTP-статусов и code в сообщения для пользователя делается в app.js.

## 6. storage.js — Модуль localStorage

```js
const STORAGE = (() => {
  const KEY = "haiku_history";
  const MAX = 100;

  function load() {
    // Прочитать из localStorage
    // Вернуть массив (или [])
  }

  function save(entry) {
    // Добавить entry в начало
    // Обрезать до 100
    // Записать в localStorage
  }

  return { load, save };
})();
```

### Формат записи в истории

```js
{
  haiku: "line1\nline2\nline3",
  keywords: "луна тишина снег",
  language: "ru",
  sharpness: 0,
  timestamp: 1719676800000  // Date.now()
}
```

## 7. style.css — правки

### Удалить
- Стили для `.wasabi-button`, `.wasabi-drop`, `.wasabi-dots`, `.wasabi-dot`, `.wasabi-status`
- SPICE-массив и всё с ним связанное (в JS)

### Добавить
- Стили для `input[type="range"]` в стиле японского минимализма:
  - Зелёный акцент (`#5c8a4a`)
  - Тонкий трэк, крупный ползунок
  - Подписи по краям

### Оставить без изменений
- Splash-экран и анимации
- Карточки, сетка, типографика
- Hero, брендинг
- Адаптивные брейкпоинты
- Empty/loading/done/error состояния
- History-карточки

```css
/* Примерные стили для range slider */
input[type="range"] {
  width: 100%;
  height: 6px;
  appearance: none;
  border-radius: 3px;
  background: #e7e3d8;
  outline: none;
}

input[type="range"]::-webkit-slider-thumb {
  appearance: none;
  width: 22px;
  height: 22px;
  border-radius: 50%;
  background: #5c8a4a;
  cursor: pointer;
  border: 2px solid #fff;
  box-shadow: 0 2px 6px rgba(0,0,0,0.12);
}

.slider-labels {
  display: flex;
  justify-content: space-between;
  color: #b3afa3;
  font-size: 12px;
  margin-top: 8px;
}
```

## 8. Сценарии ошибок на UI

| Ситуация | Что показывает UI |
|----------|-------------------|
| Валидация (фронт) | `renderError()` с текстом ошибки |
| 422 от бекенда | Показать `detail` из ответа |
| 400 moderation | Показать `detail` из ответа |
| 502 OpenAI/Moderation | Показать `detail` из ответа |
| Сеть упала (fetch failed) | «Сервер временно недоступен. Проверьте подключение к интернету» |
| Непредвиденное | «Что-то пошло не так. Попробуйте ещё раз» |

## 9. Порядок реализации

1. **Перенос файлов**: `frontend-Haiku-50/*` → `frontend/` + подпапки
2. **Разделение JS**: выделить `storage.js` и `api.js` из `script.js`
3. **Языки**: заменить 12 заглушек на 5 активных
4. **Подсчёт слов**: замена `split(/[,\n]/)` на `split by spaces/newlines + filter length >= 2`
5. **Sharpness**: кнопка → range slider, убрать SPICE-массив
6. **api.js**: замена локальной генерации на `fetch /api/generate`
7. **Обработка ошибок**: маппинг статусов + code на сообщения
8. **История**: `slice(0, 8)` → `slice(0, 100)`, ключ `haiku50_history` → `haiku_history`
9. **Clear button**: активировать при непустом поле
10. **CSS**: стили для range slider
