import { AccessGate, ConsentGate, SignInAgain } from "@/components/Gates";
import { App } from "@/components/Thread";
import { ErrorBoundary } from "@/components/ui";
import { listen } from "@/lib/thread";
import { mount } from "./mount";

listen();
mount(
  <ErrorBoundary>
    <App />
    <AccessGate />
    <ConsentGate />
    <SignInAgain />
  </ErrorBoundary>,
);
