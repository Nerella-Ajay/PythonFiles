import os
import json

# Define the file path for storing the to-do list data
TODO_FILE = 'todo_data.json'

def load_tasks():
    """Loads tasks from the JSON file."""
    if not os.path.exists(TODO_FILE):
        return []
    
    try:
        with open(TODO_FILE, 'r') as f:
            tasks = json.load(f)
            
            # Ensure loaded data is a list
            if not isinstance(tasks, list):
                print(f"Warning: Data file '{TODO_FILE}' is corrupted (not a list). Starting with an empty list.")
                return []
            
            # Sanitize and upgrade old tasks (from boolean 'done' to string 'status')
            sanitized_tasks = []
            for task in tasks:
                if isinstance(task, dict) and 'text' in task:
                    # Upgrade logic: if 'done' boolean exists, convert it to a 'status' string
                    if 'done' in task:
                        task['status'] = 'done' if task.pop('done') else 'todo'
                    # Ensure status field exists, defaulting to 'todo'
                    if 'status' not in task:
                        task['status'] = 'todo'
                    sanitized_tasks.append(task)
                else:
                    print(f"Warning: Skipping corrupted task entry: {task}")

            return sanitized_tasks
            
    except (IOError, json.JSONDecodeError):
        print(f"Error reading data file '{TODO_FILE}'. Starting with an empty list.")
        return []

def save_tasks(tasks):
    """Saves tasks to the JSON file."""
    try:
        with open(TODO_FILE, 'w') as f:
            json.dump(tasks, f, indent=4)
    except IOError:
        print(f"Error: Could not save data to '{TODO_FILE}'.")

def get_status_symbol(status):
    """Maps the status string to its corresponding display symbol."""
    if status == 'done':
        # Heavy check mark
        return '\u2713'
    elif status == 'in_progress':
        # Black right-pointing triangle
        return '\u25b6'
    elif status == 'stop':
        # 'X' for stopped tasks
        return 'X'
    else:
        # Default: empty space (for 'todo')
        return ' '

def display_tasks(tasks):
    """Displays all current tasks with their index and status."""
    if not tasks:
        print("\nYour to-do list is empty! Time to add some tasks.")
        return

    print("\n--- Current To-Do List ---")
    # Display Status Key, updated with [X] Stop
    print(f"STATUS KEY: [ ] To Do | [\u25b6] In Progress | [\u2713] Done | [X] Stop")
    print("-" * 46)
    
    for i, task in enumerate(tasks):
        status_symbol = get_status_symbol(task.get('status', 'todo'))
        print(f"{i + 1}. [{status_symbol}] {task['text']}")
    print("---------------------------------------")

def add_task(tasks, task_text):
    """Adds a new task to the list."""
    if task_text.strip():
        # Task now uses a 'status' field, defaulting to 'todo'
        tasks.append({'text': task_text.strip(), 'status': 'todo'})
        save_tasks(tasks)
        print(f"Task added: '{task_text.strip()}'")
    else:
        print("Task description cannot be empty.")

def rename_task(tasks, task_index, new_text):
    """Renames a task by its index."""
    try:
        index = int(task_index) - 1
        if 0 <= index < len(tasks):
            old_text = tasks[index]['text']
            tasks[index]['text'] = new_text.strip()
            save_tasks(tasks)
            print(f"Task renamed from '{old_text}' to '{new_text.strip()}'.")
        else:
            print("Invalid task number.")
    except ValueError:
        print("Invalid input. Please enter a number.")

def delete_task(tasks, task_index):
    """Deletes a task by its index."""
    try:
        index = int(task_index) - 1
        if 0 <= index < len(tasks):
            removed_task = tasks.pop(index)
            save_tasks(tasks)
            print(f"Task deleted: '{removed_task['text']}'")
        else:
            print("Invalid task number.")
    except ValueError:
        print("Invalid input. Please enter a number.")

def set_task_status(tasks, task_index, status):
    """Sets the status of a task by its index."""
    try:
        index = int(task_index) - 1
        if 0 <= index < len(tasks):
            tasks[index]['status'] = status
            save_tasks(tasks)
            # Use a slightly more descriptive message for status change
            status_title = status.replace('_', ' ').title()
            print(f"Task '{tasks[index]['text']}' status changed to '{status_title}'.")
        else:
            print("Invalid task number.")
    except ValueError:
        print("Invalid input. Please enter a number.")

# Helper functions for commands
def mark_done(tasks, task_index):
    set_task_status(tasks, task_index, 'done')

def mark_in_progress(tasks, task_index):
    set_task_status(tasks, task_index, 'in_progress')

def mark_stopped(tasks, task_index):
    """Marks a task as stopped, setting status to 'stop'."""
    set_task_status(tasks, task_index, 'stop')


def main():
    """Main function to run the to-do list manager."""
    tasks = load_tasks()

    while True:
        display_tasks(tasks)
        
        print("\nCommands:")
        print("  add <task description> - Add a new task (status: To Do)")
        print("  start <task number>    - Mark a task as In Progress")
        print("  stop <task number>     - Mark a task as Stopped")
        print("  done <task number>     - Mark a task as Complete")
        print("  del <task number>      - Delete a task")
        print("  rename <task number> <new text> - Rename a task")
        print("  exit                   - Save and exit the program")
        
        try:
            user_input = input("Enter command: ").strip().lower()
        except EOFError:
            print("\nNon-interactive environment detected. Exiting gracefully.")
            break
        
        if user_input.startswith("add "):
            task_description = user_input[4:].strip()
            add_task(tasks, task_description)
        
        elif user_input.startswith("start "):
            task_number = user_input[6:].strip()
            mark_in_progress(tasks, task_number)
            
        elif user_input.startswith("stop "):
            task_number = user_input[5:].strip()
            mark_stopped(tasks, task_number)

        elif user_input.startswith("done "):
            task_number = user_input[5:].strip()
            mark_done(tasks, task_number)

        elif user_input.startswith("del "):
            task_number = user_input[4:].strip()
            delete_task(tasks, task_number)

        elif user_input.startswith("rename "):
            parts = user_input.split(" ", 2)
            if len(parts) == 3:
                task_number = parts[1].strip()
                new_text = parts[2].strip()
                rename_task(tasks, task_number, new_text)
            else:
                print("Usage: rename <task number> <new text>")
            
        elif user_input == "exit":
            save_tasks(tasks)
            print("To-Do Manager closed. Have a productive day!")
            break
            
        else:
            print("Unknown command. Please try again.")

if __name__ == "__main__":
    main()