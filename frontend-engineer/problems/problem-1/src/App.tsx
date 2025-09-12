import { useState } from "react";
import "./App.css";

import Button from "./components/Button/Button";
import Input from "./components/Input/Input";
import Modal from "./components/Modal/Modal";
import Card, {
  CardActions,
  CardBody,
  CardImage,
  CardTitle,
} from "./components/Card/Card";

import viteLogo from "../public/vite.svg";

function App() {
  const [isOpen, setIsOpen] = useState(false);
  const [textValue, setTextValue] = useState("");
  const [passwordValue, setPasswordValue] = useState("");

  return (
    <div className="p-8 font-sans bg-gray-50 min-h-screen">
      <h1 className="text-3xl font-bold mb-8 text-center">Component Library</h1>

      <div className="space-y-12 max-w-6xl mx-auto">
        {/* Buttons */}
        <section>
          <h2 className="text-xl font-semibold mb-4 border-b pb-2">Buttons</h2>
          <div className="grid gap-4 grid-cols-2 sm:grid-cols-3 md:grid-cols-4">
            <Button size="large">Default</Button>
            <Button disabled>Disabled</Button>
            <Button variant="primary">Primary</Button>
            <Button variant="secondary">Secondary</Button>
            <Button variant="danger">Danger</Button>
            <Button variant="outline">Outline</Button>
            <Button variant="outline" loading>
              Loading
            </Button>
            <Button
              variant="primary"
              startIcon={<img src={viteLogo} alt="vite logo" />}
            >
              With Icon
            </Button>
          </div>
        </section>

        {/* Inputs */}
        <section>
          <h2 className="text-xl font-semibold mb-4 border-b pb-2">Inputs</h2>
          <div className="grid gap-6 sm:grid-cols-2">
            <Input
              label="Name"
              placeholder="Enter your name"
              value={textValue}
              onChange={(e) => setTextValue(e.target.value)}
              required
              fullWidth
            />
            <Input
              label="Email"
              placeholder="Enter email"
              error="Invalid email"
              fullWidth
            />
            <Input
              label="Disabled"
              placeholder="Can't type here"
              disabled
              fullWidth
            />
            <Input
              label="Password"
              type="password"
              placeholder="Enter password"
              value={passwordValue}
              onChange={(e) => setPasswordValue(e.target.value)}
              fullWidth
            />
          </div>
        </section>

        {/* Cards */}
        <section>
          <h2 className="text-xl font-semibold mb-4 border-b pb-2">Cards</h2>
          <div className="grid gap-6 sm:grid-cols-2 md:grid-cols-3">
            <Card size="medium">
              <CardTitle>Profile</CardTitle>
              <CardBody>This is the body</CardBody>
              <CardActions>
                <Button variant="secondary">Cancel</Button>
                <Button variant="primary">Save</Button>
              </CardActions>
            </Card>

            <Card size="large" border="solid">
              <CardImage src="/avatar.jpg" alt="Avatar" />
              <CardBody>
                <CardTitle>Side Card</CardTitle>
                <p>This has an image on the side</p>
              </CardBody>
            </Card>

            <Card imageFull size="large">
              <CardImage src="/avatar.jpg" />
              <CardBody>
                <CardTitle>Overlay Card</CardTitle>
                <p>Text on top of image</p>
              </CardBody>
            </Card>
          </div>
        </section>

        {/* Modal */}
        <section>
          <h2 className="text-xl font-semibold mb-4 border-b pb-2">Modal</h2>
          <Button variant="primary" onClick={() => setIsOpen(true)}>
            Open Modal
          </Button>

          <Modal isOpen={isOpen} onClose={() => setIsOpen(false)}>
            <h2 className="text-lg font-bold mb-2">Modal Title</h2>
            <p className="mb-4">This is the modal body content.</p>
            <Button variant="secondary" onClick={() => setIsOpen(false)}>
              Close
            </Button>
          </Modal>
        </section>
      </div>
    </div>
  );
}

export default App;
