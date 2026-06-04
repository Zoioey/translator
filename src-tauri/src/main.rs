// Prevents additional console window on Windows in release, DO NOT REMOVE!!
#![cfg_attr(not(debug_assertions), windows_subsystem = "windows")]

use std::process::{Child, Command};
use std::sync::Mutex;
use std::path::Path;
use tauri::Manager;

struct BackendProcess {
    child: Mutex<Option<Child>>,
}

#[tauri::command]
fn get_backend_pid(state: tauri::State<BackendProcess>) -> Result<Option<u32>, String> {
    let guard = state.child.lock().map_err(|e| e.to_string())?;
    Ok(guard.as_ref().map(|c| c.id()))
}

fn main() {
    tauri::Builder::default()
        .setup(|app| {
            #[cfg(target_os = "windows")]
            {
                let backend_paths = [
                    "_up_/build/dist/backend.exe",
                    "build/dist/backend.exe",
                    "../build/dist/backend.exe",
                ];

                let backend_path = backend_paths.iter()
                    .find(|&p| Path::new(p).exists())
                    .ok_or_else(|| {
                        eprintln!("ERROR: Backend executable not found at any expected path:");
                        for p in &backend_paths {
                            eprintln!("  - {}", p);
                        }
                        "Backend executable not found."
                    })?;

                println!("INFO: Starting backend from path: {}", backend_path);

                match Command::new(backend_path).spawn() {
                    Ok(child) => {
                        println!("INFO: Backend process started with PID: {}", child.id());
                        let state: tauri::State<BackendProcess> = app.state();
                        let lock_result = state.child.lock();
                        if let Ok(mut guard) = lock_result {
                            *guard = Some(child);
                        } else {
                            eprintln!("ERROR: Failed to acquire lock on backend process state");
                        }
                    }
                    Err(e) => {
                        eprintln!("ERROR: Failed to start backend process: {}", e);
                        return Err(format!("Failed to start backend: {}", e).into());
                    }
                }
            }

            #[cfg(not(target_os = "windows"))]
            {
                eprintln!("WARNING: Backend startup not implemented for this platform");
            }

            Ok(())
        })
        .manage(BackendProcess {
            child: Mutex::new(None),
        })
        .invoke_handler(tauri::generate_handler![get_backend_pid])
        .on_window_event(|window, event| {
            if let tauri::WindowEvent::CloseRequested { .. } = event {
                #[cfg(target_os = "windows")]
                {
                    let state: tauri::State<BackendProcess> = window.state();
                    let lock_result = state.child.lock();
                    if let Ok(mut guard) = lock_result {
                        if let Some(mut child) = guard.take() {
                            println!("INFO: Terminating backend process with PID: {}", child.id());
                            if let Err(e) = child.kill() {
                                eprintln!("ERROR: Failed to kill backend: {}", e);
                            } else {
                                match child.wait() {
                                    Ok(status) => println!("INFO: Backend exited: {:?}", status),
                                    Err(e) => eprintln!("ERROR: wait() failed: {}", e),
                                }
                            }
                        }
                    }
                }
            }
        })
        .run(tauri::generate_context!())
        .expect("error while running tauri application");
}