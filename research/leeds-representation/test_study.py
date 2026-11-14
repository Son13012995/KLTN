import unittest
import numpy as np
import torch
from run_study import fit_weighting, transform_counts, contrastive_loss, augment

class ScientificContracts(unittest.TestCase):
    def test_test_only_graphword_never_enters_vocabulary(self):
        train=np.array([[1,0,2],[2,0,1],[3,0,0]])
        test=np.array([[0,10**6,1]])
        keep,idf=fit_weighting(train,2)
        self.assertEqual(keep.tolist(),[True,False,True])
        a=transform_counts(test,keep,idf)
        test[0,1]=0
        np.testing.assert_array_equal(a,transform_counts(test,keep,idf))
        np.testing.assert_allclose(idf,[0,np.log(3/2)])

    def test_unseen_only_document_retained_as_zero(self):
        train=np.array([[1,0],[2,0],[0,0]])
        keep,idf=fit_weighting(train,2)
        test=np.array([[0,10]])
        np.testing.assert_array_equal(transform_counts(test,keep,idf),[[0]])

    def test_correct_contrastive_pairs_have_lower_loss(self):
        z=torch.eye(5,requires_grad=True)
        good=contrastive_loss(z,z,.2)
        bad=contrastive_loss(z,z.roll(1,0),.2)
        self.assertLess(good.item(),bad.item())
        good.backward()
        self.assertTrue(torch.isfinite(z.grad).all())

    def test_no_mask_preserves_direction_and_mask_cannot_add_features(self):
        x=torch.tensor([[0.,3.,4.],[2.,0.,0.]])
        clean=augment(x,0.)
        np.testing.assert_allclose(torch.nn.functional.normalize(clean,dim=1),
                                   torch.nn.functional.normalize(x,dim=1),atol=1e-6)
        torch.manual_seed(1)
        masked=augment(x,.5)
        self.assertTrue(torch.all(masked[x==0]==0))

if __name__=='__main__':
    unittest.main()
