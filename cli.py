from textual.app import App, ComposeResult
from textual.widgets import Header, Footer, DataTable
from textual.binding import Binding
from textual.coordinate import Coordinate
import subprocess

class KubeTable(DataTable):
    """Interactive table for kubectl resources"""
    
    def __init__(self, title: str, command: str, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.title = title
        self.command = command
        self.border_title = title
        self.cursor_type = "row"
        self.zebra_stripes = True
        self.show_cursor = False
        
    async def on_mount(self) -> None:
        self.set_interval(2.0, self.refresh_data)
        await self.refresh_data()
    
    def on_focus(self) -> None:
        self.show_cursor = True
    
    def on_blur(self) -> None:
        self.show_cursor = False
        
    async def refresh_data(self) -> None:
        """Fetch and update table data"""
        try:
            output = subprocess.check_output(
                self.command,
                shell=True,
                stderr=subprocess.DEVNULL
            ).decode()
            
            lines = output.strip().split('\n')
            if not lines:
                return
            
            current_cursor_row = self.cursor_row if self.row_count > 0 else 0
            selected_row_name = None
            
            if self.row_count > 0 and current_cursor_row < self.row_count:
                try:
                    coordinate = Coordinate(current_cursor_row, 0)
                    cell_value = self.get_cell_at(coordinate)
                    selected_row_name = str(cell_value)
                except:
                    pass
                
            self.clear(columns=True)
            
            headers = lines[0].split()
            for header in headers:
                self.add_column(header, key=header)
            
            new_selected_row = 0
            for idx, line in enumerate(lines[1:]):
                parts = line.split(None, len(headers) - 1)
                
                if len(parts) < len(headers):
                    parts.extend([''] * (len(headers) - len(parts)))
                elif len(parts) > len(headers):
                    parts = parts[:len(headers)]
                
                self.add_row(*parts)
                
                if selected_row_name and parts and str(parts[0]) == selected_row_name:
                    new_selected_row = idx
            
            if self.row_count > 0:
                target_row = min(new_selected_row if selected_row_name else current_cursor_row, 
                               self.row_count - 1)
                if target_row != self.cursor_row:
                    self.move_cursor(row=target_row)
                    
        except Exception as e:
            self.clear(columns=True)
            self.add_column("Error")
            self.add_row(str(e))

class LazyK8s(App):
    """Minimal TUI for Minikube cluster management"""
    
    CSS = """
    Screen {
        layout: grid;
        grid-size: 2 4;
        grid-gutter: 1;
    }
    
    #deployments { column-span: 1; row-span: 1; }
    #pods { column-span: 1; row-span: 1; }
    #hpa { column-span: 1; row-span: 1; }
    #top_pods { column-span: 1; row-span: 2; }
    #services { column-span: 1; row-span: 2; }
    
    DataTable {
        border: round $primary-lighten-1;
        height: 100%;
    }
    
    DataTable:focus {
        border: round $accent;
    }
    
    DataTable > .datatable--cursor {
        background: $accent 30%;
    }
    
    Header {
        background: $surface;
    }
    
    Footer {
        background: $surface;
    }
    """
    
    BINDINGS = [
        Binding("q", "quit", "Quit"),
        Binding("d", "delete", "Delete"),
        Binding("l", "logs", "Logs"),
        Binding("r", "restart", "Restart"),
        Binding("e", "describe", "Describe"),
        Binding("y", "yaml", "YAML"),
    ]
    
    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        yield KubeTable("Deployments", "kubectl get deployments", id="deployments")
        yield KubeTable("Pods", "kubectl get pods", id="pods")
        yield KubeTable("HPA", "kubectl get hpa", id="hpa")
        yield KubeTable("Resources", "kubectl top pods", id="top_pods")
        yield KubeTable("Services", "kubectl get svc", id="services")
        yield Footer()
    
    def get_selected_resource(self, table: KubeTable):
        """Get selected resource from table"""
        if not isinstance(table, KubeTable) or table.row_count == 0:
            return None, None
        
        try:
            coordinate = Coordinate(table.cursor_row, 0)
            resource_name = str(table.get_cell_at(coordinate))
            
            title_lower = table.title.lower()
            if "deployment" in title_lower:
                resource_type = "deployment"
            elif "pod" in title_lower and "resource" not in title_lower:
                resource_type = "pod"
            elif "service" in title_lower:
                resource_type = "service"
            elif "hpa" in title_lower:
                resource_type = "hpa"
            else:
                resource_type = None
            
            return resource_name, resource_type
        except Exception:
            return None, None
    
    def action_delete(self) -> None:
        """Delete selected resource"""
        focused = self.focused
        resource_name, resource_type = self.get_selected_resource(focused)
        
        if resource_name and resource_type:
            self.run_kubectl_command(f"kubectl delete {resource_type} {resource_name}")
        elif resource_name:
            self.notify("Cannot delete from this view", severity="warning")
    
    def action_logs(self) -> None:
        """Show logs for selected pod"""
        focused = self.focused
        if not isinstance(focused, KubeTable) or "pod" not in focused.title.lower() or "resource" in focused.title.lower():
            self.notify("Select a pod", severity="warning")
            return
        
        resource_name, resource_type = self.get_selected_resource(focused)
        
        if resource_name and resource_type == "pod":
            try:
                logs = subprocess.check_output(
                    f"kubectl logs {resource_name} --tail=50",
                    shell=True,
                    stderr=subprocess.STDOUT,
                    timeout=5
                ).decode()
                
                if len(logs) > 500:
                    logs = logs[-500:] + "\n...(truncated)"
                
                self.notify(f"{resource_name}\n{logs}", timeout=15)
            except subprocess.CalledProcessError as e:
                self.notify(f"Error: {e.output.decode()}", severity="error")
            except subprocess.TimeoutExpired:
                self.notify("Timeout", severity="warning")
    
    def action_restart(self) -> None:
        """Restart selected deployment"""
        focused = self.focused
        if not isinstance(focused, KubeTable) or "deployment" not in focused.title.lower():
            self.notify("Select a deployment", severity="warning")
            return
        
        resource_name, resource_type = self.get_selected_resource(focused)
        
        if resource_name and resource_type == "deployment":
            self.run_kubectl_command(f"kubectl rollout restart deployment {resource_name}")
    
    def action_describe(self) -> None:
        """Describe selected resource"""
        focused = self.focused
        resource_name, resource_type = self.get_selected_resource(focused)
        
        if resource_name and resource_type:
            try:
                desc = subprocess.check_output(
                    f"kubectl describe {resource_type} {resource_name}",
                    shell=True,
                    stderr=subprocess.STDOUT,
                    timeout=5
                ).decode()
                
                if len(desc) > 1000:
                    desc = desc[:1000] + "\n...(use kubectl describe for full output)"
                
                self.notify(f"{resource_type}: {resource_name}\n{desc}", timeout=20)
            except Exception as e:
                self.notify(f"Error: {e}", severity="error")
    
    def action_yaml(self) -> None:
        """Get YAML for selected resource"""
        focused = self.focused
        resource_name, resource_type = self.get_selected_resource(focused)
        
        if resource_name and resource_type:
            self.notify(f"kubectl get {resource_type} {resource_name} -o yaml")
    
    def run_kubectl_command(self, command: str) -> None:
        """Execute kubectl command"""
        try:
            subprocess.run(
                command, 
                shell=True, 
                check=True,
                capture_output=True,
                text=True,
                timeout=10
            )
            self.notify(f"✓ {command}")
        except subprocess.CalledProcessError as e:
            self.notify(f"✗ {e.stderr}", severity="error")
        except subprocess.TimeoutExpired:
            self.notify("✗ Timeout", severity="error")

def main():
    """Main entry point for lazyk8s"""
    app = LazyK8s()
    app.run()

if __name__ == "__main__":
    main()
