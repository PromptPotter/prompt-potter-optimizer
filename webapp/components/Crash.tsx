import { Component, type ReactNode } from "react";
import { Button, Failure } from "@/components/ui";
import { reportIncident } from "@/lib/diagnostics";

/** A page that broke says so, and keeps the way on. */
export class Crash extends Component<{ children: ReactNode }, { broke: boolean }> {
  override state = { broke: false };
  static getDerivedStateFromError() {
    return { broke: true };
  }
  override componentDidCatch(e: unknown) {
    reportIncident(e, { surface: "page" });
  }
  override render() {
    if (!this.state.broke) return this.props.children;
    return (
      <div className="login">
        <main>
          <Failure failure={{ message: "This page broke. The run itself is untouched: it lives on the server." }}>
            <Button main onClick={() => window.location.reload()}>
              Load the page again
            </Button>
          </Failure>
        </main>
      </div>
    );
  }
}
