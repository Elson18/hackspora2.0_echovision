import React, { useEffect, useState } from "react";
import { getDepartments, createDepartment, deleteDepartment } from "../../api/departments";
import { Loader2, Plus, Building2, Trash } from "lucide-react";
import Card from "../../components/ui/Card";
import Button from "../../components/ui/Button";
import Input from "../../components/ui/Input";
import Modal from "../../components/ui/Modal";
import Toast from "../../components/ui/Toast";

export const AdminDepartments: React.FC = () => {
  const [departments, setDepartments] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);
  const [modalOpen, setModalOpen] = useState(false);
  
  // Create form states
  const [name, setName] = useState("");
  const [description, setDescription] = useState("");
  const [submitting, setSubmitting] = useState(false);

  const [toastMsg, setToastMsg] = useState("");
  const [toastOpen, setToastOpen] = useState(false);

  const fetchList = async () => {
    try {
      setLoading(true);
      const res = await getDepartments();
      if (res.success) {
        setDepartments(res.data);
      }
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchList();
  }, []);

  const handleCreateSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setSubmitting(true);
    try {
      const res = await createDepartment({ name, description });
      if (res.success) {
        setToastMsg("Department created successfully.");
        setToastOpen(true);
        setModalOpen(false);
        setName("");
        setDescription("");
        fetchList();
      }
    } catch (err: any) {
      setToastMsg(err.message || "Failed to create department.");
      setToastOpen(true);
    } finally {
      setSubmitting(false);
    }
  };

  const handleDelete = async (id: string) => {
    if (!window.confirm("Are you sure you want to delete this department?")) return;
    try {
      const res = await deleteDepartment(id);
      if (res.success) {
        setToastMsg("Department deleted.");
        setToastOpen(true);
        setDepartments(prev => prev.filter(d => d._id !== id));
      }
    } catch (err: any) {
      setToastMsg(err.message || "Deletion failed.");
      setToastOpen(true);
    }
  };

  if (loading) {
    return (
      <div className="h-[60vh] flex flex-col items-center justify-center gap-2">
        <Loader2 className="animate-spin text-brand-primary" size={32} />
        <p className="text-sm text-brand-textSecondary font-medium">Loading departments registry...</p>
      </div>
    );
  }

  return (
    <div className="space-y-6 font-sans text-left pb-12">
      <div className="flex items-center justify-between gap-4 border-b border-brand-border pb-6">
        <div>
          <h1 className="text-3xl font-bold tracking-tight text-brand-textPrimary">Department Profiles</h1>
          <p className="text-brand-textSecondary mt-1 text-sm md:text-base">
            Configure municipal departments and review operational load profiles.
          </p>
        </div>
        <Button size="sm" onClick={() => setModalOpen(true)}>
          <Plus size={16} className="mr-1" /> Add Department
        </Button>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {departments.map((dept) => (
          <Card key={dept._id} className="bg-white border border-brand-border p-6 flex flex-col justify-between" hoverable>
            <div className="space-y-3">
              <div className="flex justify-between items-start">
                <div className="h-10 w-10 rounded-xl bg-blue-50 text-brand-primary flex items-center justify-center border border-blue-100">
                  <Building2 size={22} />
                </div>
                <button
                  onClick={() => handleDelete(dept._id)}
                  className="text-brand-textMuted hover:text-brand-danger p-1 rounded transition-colors"
                >
                  <Trash size={16} />
                </button>
              </div>
              <div>
                <h3 className="font-bold text-base text-brand-textPrimary">{dept.name}</h3>
                <p className="text-xs text-brand-textSecondary leading-relaxed mt-1">{dept.description || "No description provided."}</p>
              </div>
            </div>

            <div className="border-t border-brand-border mt-4 pt-3 grid grid-cols-2 gap-4 text-center">
              <div>
                <span className="text-[10px] text-brand-textMuted uppercase font-bold tracking-wider">Active Officers</span>
                <strong className="block text-base mt-0.5 text-brand-textPrimary">3</strong>
              </div>
              <div>
                <span className="text-[10px] text-brand-textMuted uppercase font-bold tracking-wider">Assigned Cases</span>
                <strong className="block text-base mt-0.5 text-brand-textPrimary">14</strong>
              </div>
            </div>
          </Card>
        ))}
      </div>

      {/* Creation Modal */}
      <Modal isOpen={modalOpen} onClose={() => setModalOpen(false)} title="Create Department">
        <form onSubmit={handleCreateSubmit} className="space-y-4 text-left">
          <Input
            label="Department Name"
            placeholder="e.g. Roads Maintenance"
            value={name}
            onChange={(e) => setName(e.target.value)}
            required
          />

          <div>
            <label className="block text-sm font-medium text-brand-textPrimary mb-1.5">Description</label>
            <textarea
              placeholder="Roles and responsibilities..."
              value={description}
              onChange={(e) => setDescription(e.target.value)}
              className="w-full border border-brand-border rounded-lg p-2.5 text-sm text-brand-textPrimary focus:outline-none focus:border-brand-primary"
              rows={3}
            />
          </div>

          <div className="flex justify-end gap-2 pt-2">
            <Button variant="secondary" type="button" onClick={() => setModalOpen(false)}>
              Cancel
            </Button>
            <Button type="submit" loading={submitting}>
              Create
            </Button>
          </div>
        </form>
      </Modal>

      <Toast message={toastMsg} isOpen={toastOpen} onClose={() => setToastOpen(false)} />
    </div>
  );
};
export default AdminDepartments;
