// Импорт макросов и типов из стандартной библиотеки.
// В Rust макросы (например, println!) помечаются восклицательным знаком
use std::fmt;
use std::fs;
use std::io::{self, Write};
use std::str::FromStr;

// Импорт трейтов сериализации/десериализации из крейта serde
use serde::{Deserialize, Serialize};

/// Перечисление (enum) для приоритета задачи.
/// Атрибут #[derive(...)] автоматически генерирует реализации трейтов:
/// - Debug: для отладочного вывода ({:?})
/// - Clone, Copy: для копирования значения (приоритет - простой тип без кучи)
/// - PartialEq: для сравнения через ==
/// - Serialize, Deserialize: для сохранения в JSON
#[derive(Debug, Clone, Copy, PartialEq, Serialize, Deserialize)]
enum Priority {
    Low,
    Medium,
    High,
}

/// Реализация трейта Display для красивого вывода приоритета.
/// В Rust нельзя перегрузить оператор приведения к строке, вместо этого
/// реализуется стандартный трейт std::fmt::Display.
impl fmt::Display for Priority {
    fn fmt(&self, f: &mut fmt::Formatter<'_>) -> fmt::Result {
        // Сопоставление с образцом (match) по ссылке self
        let s = match self {
            Priority::Low => "Низкий",
            Priority::Medium => "Средний",
            Priority::High => "Высокий",
        };
        // Запись строки в форматтер
        write!(f, "{}", s)
    }
}

/// Реализация трейта FromStr позволяет парсить приоритет из строки.
/// Это идиоматичный способ преобразования строки в тип с обработкой ошибок.
impl FromStr for Priority {
    // Связанный тип ошибки: в случае неудачи вернем строку с описанием.
    type Err = String;

    fn from_str(s: &str) -> Result<Self, Self::Err> {
        // Приводим строку к нижнему регистру и убираем пробелы
        match s.trim().to_lowercase().as_str() {
            "low" | "1" | "н" => Ok(Priority::Low),
            "medium" | "2" | "с" => Ok(Priority::Medium),
            "high" | "3" | "в" => Ok(Priority::High),
            _ => Err(format!("Неизвестный приоритет: '{}'. Используйте low/medium/high (1/2/3)", s)),
        }
    }
}

/// Структура задачи.
/// Поля приватны для текущего модуля, доступ осуществляется через методы.
#[derive(Debug, Clone, Serialize, Deserialize)]
struct Task {
    id: u32,
    title: String,
    priority: Priority,
    completed: bool,
}

/// Реализация методов для структуры Task.
impl Task {
    /// Конструктор новой задачи (ассоциированная функция без self).
    fn new(id: u32, title: String, priority: Priority) -> Self {
        Task {
            id,
            title,
            priority,
            completed: false,
        }
    }

    /// Метод для отображения задачи в виде одной строки.
    /// Принимает &self - неизменяемую ссылку (заимствование без передачи владения).
    fn format_line(&self) -> String {
        let status = if self.completed { "[x]" } else { "[ ]" };
        format!(
            "{} ID: {:<3} | Приоритет: {:<8} | {}",
            status, self.id, self.priority.to_string(), self.title
        )
    }
}

/// Структура хранилища задач
#[derive(Debug, Default, Serialize, Deserialize)]
struct TodoList {
    tasks: Vec<Task>, // Вектор (динамический массив) задач, владеет элементами
    next_id: u32,     // Счетчик для генерации уникальных ID
}

impl TodoList {
    /// Создает пустой список задач
    fn new() -> Self {
        TodoList {
            tasks: Vec::new(),
            next_id: 1,
        }
    }

    /// Добавляет новую задачу. Принимает изменяемую ссылку &mut self,
    /// чтобы изменять внутреннее состояние
    fn add_task(&mut self, title: String, priority: Priority) {
        let id = self.next_id;
        let task = Task::new(id, title, priority);
        // Метод push перемещает (move) task внутрь вектора.
        // После этого переменная task больше не может использоваться (правила владения).
        self.tasks.push(task);
        self.next_id += 1;
        println!("Задача #{} успешно добавлена", id);
    }

    /// Выводит все задачи в консоль.
    fn list_tasks(&self) {
        if self.tasks.is_empty() {
            println!("Список задач пуст");
            return;
        }
        println!("\nСписок задач:");
        // Итерация по ссылкам на элементы (&self.tasks)
        for task in &self.tasks {
            println!("{}", task.format_line());
        }
        println!("\n");
    }

    /// Отмечает задачу как выполненную по ID.
    /// Возвращает Result: Ok(()) при успехе или Err(String) с описанием ошибки.
    fn complete_task(&mut self, id: u32) -> Result<(), String> {
        // iter_mut() дает изменяемые ссылки на элементы вектора.
        // find ищет первый элемент, удовлетворяющий условию.
        match self.tasks.iter_mut().find(|t| t.id == id) {
            Some(task) => {
                if task.completed {
                    return Err(format!("Задача #{} уже выполнена", id));
                }
                task.completed = true;
                Ok(())
            }
            None => Err(format!("Задача с ID {} не найдена", id)),
        }
    }

    /// Удаляет задачу по ID
    fn delete_task(&mut self, id: u32) -> Result<(), String> {
        // position возвращает индекс элемента в векторе (Option<usize>)
        if let Some(pos) = self.tasks.iter().position(|t| t.id == id) {
            // remove сдвигает элементы и возвращает удаленный элемент
            self.tasks.remove(pos);
            Ok(())
        } else {
            Err(format!("Задача с ID {} не найдена", id))
        }
    }

    /// Сохраняет список задач в JSON-файл
    fn save_to_file(&self, path: &str) -> Result<(), String> {
        // serde_json::to_string_pretty возвращает Result<String, serde_json::Error>
        let json_data = serde_json::to_string_pretty(self)
            .map_err(|e| format!("Ошибка сериализации: {}", e))?;
        // fs::write создает/перезаписывает файл и возвращает io::Result<()>
        fs::write(path, json_data)
            .map_err(|e| format!("Ошибка записи файла '{}': {}", path, e))?;
        Ok(())
    }

    /// Загружает список задач из JSON-файла
    /// Возвращает Result<TodoList, String>
    fn load_from_file(path: &str) -> Result<Self, String> {
        // Если файла нет, возвращаем пустой список (обработка ошибок через match)
        match fs::read_to_string(path) {
            Ok(content) => {
                // Десериализация из строки
                serde_json::from_str(&content)
                    .map_err(|e| format!("Ошибка: {}", e))
            }
            Err(_) => {
                println!("Файл '{}' не найден. Создан новый список задач", path);
                Ok(TodoList::new())
            }
        }
    }
}

/// Функция для чтения строки из стандартного ввода (stdin).
/// Возвращает Result<String, String>.
fn read_input(prompt: &str) -> Result<String, String> {
    print!("{}", prompt);
    // stdout буферизуется, поэтому нужно явно сбросить буфер (flush),
    // чтобы приглашение появилось до ввода пользователя.
    io::stdout().flush().map_err(|e| e.to_string())?;

    let mut input = String::new();
    io::stdin()
        .read_line(&mut input)
        .map_err(|e| format!("Ошибка чтения ввода: {}", e))?;
    Ok(input.trim().to_string())
}

/// Главная функция программы.
/// Возвращает Result<(), Box<dyn std::error::Error>> - идиоматичный способ
/// обработки любых ошибок в main.
fn main() -> Result<(), Box<dyn std::error::Error>> {
    let data_file = "tasks.json";
    // Загружаем состояние при старте
    let mut todo_list = TodoList::load_from_file(data_file)?;

    println!("Менеджер задач");

    // Бесконечный цикл REPL (Read-Eval-Print Loop)
    loop {
        println!("Доступные команды: add | list | done | del | exit");
        let cmd = read_input("Введите команду: ")?;

        // match по строке (трейт AsRef<str> позволяет сравнивать &String со &str)
        match cmd.as_str() {
            "add" => {
                let title = read_input("Введите название задачи: ")?;
                if title.is_empty() {
                    println!("Название не может быть пустым");
                    continue;
                }
                let prio_str = read_input("Приоритет (low/medium/high или 1/2/3) [medium]: ")?;
                // Если ввод пустой - используем Medium, иначе парсим через FromStr
                let priority = if prio_str.is_empty() {
                    Priority::Medium
                } else {
                    // Оператор ? работает с Result: при ошибке произойдет ранний возврат,
                    // но так как мы внутри цикла и не хотим завершать программу,
                    // обработаем ошибку через match.
                    match Priority::from_str(&prio_str) {
                        Ok(p) => p,
                        Err(e) => {
                            println!("{}", e);
                            continue;
                        }
                    }
                };
                todo_list.add_task(title, priority);
                todo_list.save_to_file(data_file)?;
            }
            "list" => {
                todo_list.list_tasks();
            }
            "done" => {
                let id_str = read_input("Введите ID выполненной задачи: ")?;
                // Парсинг числа с обработкой ошибки
                let id: u32 = match id_str.parse() {
                    Ok(n) => n,
                    Err(_) => {
                        println!("Некорректный ID (ожидается целое число)");
                        continue;
                    }
                };
                match todo_list.complete_task(id) {
                    Ok(_) => {
                        println!("Задача #{} отмечена как выполненная", id);
                        todo_list.save_to_file(data_file)?;
                    }
                    Err(e) => println!("{}", e),
                }
            }
            "del" => {
                let id_str = read_input("Введите ID задачи для удаления: ")?;
                let id: u32 = match id_str.parse() {
                    Ok(n) => n,
                    Err(_) => {
                        println!("Некорректный ID");
                        continue;
                    }
                };
                match todo_list.delete_task(id) {
                    Ok(_) => {
                        println!("Задача #{} удалена", id);
                        todo_list.save_to_file(data_file)?;
                    }
                    Err(e) => println!("{}", e),
                }
            }
            "exit" | "quit" => {
                todo_list.save_to_file(data_file)?;
                println!("Данные сохранены");
                break;
            }
            _ => {
                println!("Неизвестная команда: '{}'", cmd);
            }
        }
    }

    Ok(())
}
